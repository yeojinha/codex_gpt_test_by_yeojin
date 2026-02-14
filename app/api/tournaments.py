from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.league import LeagueMember, LeagueRole
from app.models.tournament import Match, MatchStatus, Registration, RegistrationStatus, Tournament
from app.models.user import User
from app.schemas.tournament import (
    MatchOut,
    RegistrationCreate,
    RegistrationOut,
    ScoreSubmission,
    TournamentCreate,
    TournamentOut,
    TournamentUpdate,
)
from app.services.bracket import build_single_elimination_pairs

router = APIRouter(prefix="/leagues/{league_id}/tournaments", tags=["tournaments"])


def _league_member(db: Session, league_id: int, user_id: int) -> LeagueMember | None:
    return db.scalar(select(LeagueMember).where(LeagueMember.league_id == league_id, LeagueMember.user_id == user_id))


@router.get("", response_model=list[TournamentOut])
def list_tournaments(league_id: int, db: Session = Depends(get_db)):
    return list(db.scalars(select(Tournament).where(Tournament.league_id == league_id)))


@router.post("", response_model=TournamentOut)
def create_tournament(league_id: int, payload: TournamentCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _league_member(db, league_id, current_user.id)
    if not membership or membership.role not in {LeagueRole.owner, LeagueRole.admin, LeagueRole.mod}:
        raise HTTPException(status_code=403, detail="Insufficient role")
    tournament = Tournament(league_id=league_id, **payload.model_dump())
    db.add(tournament)
    db.commit()
    db.refresh(tournament)
    return tournament


@router.get("/{tournament_id}", response_model=TournamentOut)
def get_tournament(league_id: int, tournament_id: int, db: Session = Depends(get_db)):
    tournament = db.get(Tournament, tournament_id)
    if not tournament or tournament.league_id != league_id:
        raise HTTPException(status_code=404, detail="Tournament not found")
    return tournament


@router.patch("/{tournament_id}", response_model=TournamentOut)
def update_tournament(league_id: int, tournament_id: int, payload: TournamentUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _league_member(db, league_id, current_user.id)
    if not membership or membership.role not in {LeagueRole.owner, LeagueRole.admin, LeagueRole.mod}:
        raise HTTPException(status_code=403, detail="Insufficient role")
    tournament = db.get(Tournament, tournament_id)
    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")
    for key, value in payload.model_dump(exclude_none=True).items():
        setattr(tournament, key, value)
    db.commit()
    db.refresh(tournament)
    return tournament


@router.post("/{tournament_id}/register", response_model=RegistrationOut)
def register(league_id: int, tournament_id: int, payload: RegistrationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    tournament = db.get(Tournament, tournament_id)
    if not tournament or tournament.league_id != league_id:
        raise HTTPException(status_code=404, detail="Tournament not found")
    status = RegistrationStatus.approved if tournament.auto_approve else RegistrationStatus.pending
    registration = db.scalar(select(Registration).where(Registration.tournament_id == tournament_id, Registration.user_id == current_user.id))
    if registration:
        return registration
    registration = Registration(tournament_id=tournament_id, user_id=current_user.id, team_name=payload.team_name, status=status)
    db.add(registration)
    db.commit()
    db.refresh(registration)
    return registration


@router.post("/{tournament_id}/registrations/{registration_id}/approve", response_model=RegistrationOut)
def approve_registration(league_id: int, tournament_id: int, registration_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _league_member(db, league_id, current_user.id)
    if not membership or membership.role not in {LeagueRole.owner, LeagueRole.admin, LeagueRole.mod}:
        raise HTTPException(status_code=403, detail="Insufficient role")
    reg = db.get(Registration, registration_id)
    if not reg or reg.tournament_id != tournament_id:
        raise HTTPException(status_code=404, detail="Registration not found")
    reg.status = RegistrationStatus.approved
    db.commit()
    db.refresh(reg)
    return reg


@router.post("/{tournament_id}/bracket/generate", response_model=list[MatchOut])
def generate_bracket(league_id: int, tournament_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _league_member(db, league_id, current_user.id)
    if not membership or membership.role not in {LeagueRole.owner, LeagueRole.admin, LeagueRole.mod}:
        raise HTTPException(status_code=403, detail="Insufficient role")
    regs = list(db.scalars(select(Registration).where(Registration.tournament_id == tournament_id, Registration.status == RegistrationStatus.approved)))
    if len(regs) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 approved registrations")
    participant_ids = [r.user_id for r in regs]
    pairs = build_single_elimination_pairs(participant_ids)
    db.query(Match).filter(Match.tournament_id == tournament_id).delete()
    matches = []
    for idx, pair in enumerate(pairs, start=1):
        m = Match(tournament_id=tournament_id, round_number=1, slot_number=idx, participant_a_id=pair[0], participant_b_id=pair[1])
        db.add(m)
        matches.append(m)
    db.commit()
    for m in matches:
        db.refresh(m)
    return matches


@router.get("/{tournament_id}/matches", response_model=list[MatchOut])
def list_matches(league_id: int, tournament_id: int, db: Session = Depends(get_db)):
    return list(db.scalars(select(Match).where(Match.tournament_id == tournament_id).order_by(Match.round_number, Match.slot_number)))


@router.post("/{tournament_id}/matches/{match_id}/submit", response_model=MatchOut)
def submit_score(league_id: int, tournament_id: int, match_id: int, payload: ScoreSubmission, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    match = db.get(Match, match_id)
    if not match or match.tournament_id != tournament_id:
        raise HTTPException(status_code=404, detail="Match not found")
    if current_user.id not in {match.participant_a_id, match.participant_b_id}:
        raise HTTPException(status_code=403, detail="Only participants can submit")
    match.score_a = payload.score_a
    match.score_b = payload.score_b
    match.winner_id = match.participant_a_id if payload.score_a > payload.score_b else match.participant_b_id
    match.status = MatchStatus.submitted
    db.commit()
    db.refresh(match)
    return match


@router.post("/{tournament_id}/matches/{match_id}/confirm", response_model=MatchOut)
def confirm_score(league_id: int, tournament_id: int, match_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    match = db.get(Match, match_id)
    if not match or match.tournament_id != tournament_id:
        raise HTTPException(status_code=404, detail="Match not found")
    if current_user.id not in {match.participant_a_id, match.participant_b_id}:
        raise HTTPException(status_code=403, detail="Only participants can confirm")
    if match.status != MatchStatus.submitted:
        raise HTTPException(status_code=400, detail="Match not submitted")
    match.status = MatchStatus.confirmed
    db.commit()
    db.refresh(match)
    return match
