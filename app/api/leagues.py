from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.league import League, LeagueMember, LeagueRole
from app.models.user import User
from app.schemas.league import LeagueCreate, LeagueOut, LeagueUpdate, MembershipOut

router = APIRouter(prefix="/leagues", tags=["leagues"])


def _require_manager(db: Session, league_id: int, user_id: int):
    membership = db.scalar(select(LeagueMember).where(LeagueMember.league_id == league_id, LeagueMember.user_id == user_id))
    if not membership or membership.role not in {LeagueRole.owner, LeagueRole.admin, LeagueRole.mod}:
        raise HTTPException(status_code=403, detail="Insufficient role")


@router.get("", response_model=list[LeagueOut])
def list_leagues(db: Session = Depends(get_db)):
    return list(db.scalars(select(League).order_by(League.id.desc())))


@router.post("", response_model=LeagueOut)
def create_league(payload: LeagueCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    league = League(name=payload.name, description=payload.description, owner_id=current_user.id)
    db.add(league)
    db.flush()
    db.add(LeagueMember(league_id=league.id, user_id=current_user.id, role=LeagueRole.owner))
    db.commit()
    db.refresh(league)
    return league


@router.get("/{league_id}", response_model=LeagueOut)
def get_league(league_id: int, db: Session = Depends(get_db)):
    league = db.get(League, league_id)
    if not league:
        raise HTTPException(status_code=404, detail="League not found")
    return league


@router.patch("/{league_id}", response_model=LeagueOut)
def update_league(league_id: int, payload: LeagueUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _require_manager(db, league_id, current_user.id)
    league = db.get(League, league_id)
    if not league:
        raise HTTPException(status_code=404, detail="League not found")
    if payload.name is not None:
        league.name = payload.name
    if payload.description is not None:
        league.description = payload.description
    db.commit()
    db.refresh(league)
    return league


@router.post("/{league_id}/join", response_model=MembershipOut)
def join_league(league_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not db.get(League, league_id):
        raise HTTPException(status_code=404, detail="League not found")
    existing = db.scalar(select(LeagueMember).where(LeagueMember.league_id == league_id, LeagueMember.user_id == current_user.id))
    if existing:
        return existing
    membership = LeagueMember(league_id=league_id, user_id=current_user.id, role=LeagueRole.participant)
    db.add(membership)
    db.commit()
    db.refresh(membership)
    return membership


@router.post("/{league_id}/leave")
def leave_league(league_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = db.scalar(select(LeagueMember).where(LeagueMember.league_id == league_id, LeagueMember.user_id == current_user.id))
    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")
    if membership.role == LeagueRole.owner:
        raise HTTPException(status_code=400, detail="Owner cannot leave")
    db.delete(membership)
    db.commit()
    return {"ok": True}


@router.get("/{league_id}/members", response_model=list[MembershipOut])
def members(league_id: int, db: Session = Depends(get_db)):
    return list(db.scalars(select(LeagueMember).where(LeagueMember.league_id == league_id)))


@router.post("/{league_id}/members/{user_id}/role", response_model=MembershipOut)
def set_role(league_id: int, user_id: int, role: LeagueRole, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _require_manager(db, league_id, current_user.id)
    membership = db.scalar(select(LeagueMember).where(LeagueMember.league_id == league_id, LeagueMember.user_id == user_id))
    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")
    membership.role = role
    db.commit()
    db.refresh(membership)
    return membership
