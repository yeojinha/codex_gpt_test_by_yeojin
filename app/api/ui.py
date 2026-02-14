from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.league import League
from app.models.tournament import Match, Tournament

router = APIRouter(tags=["ui"], include_in_schema=False)
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def index(request: Request, db: Session = Depends(get_db)):
    leagues = list(db.scalars(select(League).order_by(League.id.desc())))
    return templates.TemplateResponse("league_list.html", {"request": request, "leagues": leagues})


@router.get("/leagues/{league_id}")
def league_detail(league_id: int, request: Request, db: Session = Depends(get_db)):
    league = db.get(League, league_id)
    tournaments = list(db.scalars(select(Tournament).where(Tournament.league_id == league_id)))
    return templates.TemplateResponse("league_detail.html", {"request": request, "league": league, "tournaments": tournaments})


@router.get("/create-league")
def create_league_page(request: Request):
    return templates.TemplateResponse("create_league.html", {"request": request})


@router.get("/leagues/{league_id}/tournaments/{tournament_id}")
def tournament_detail(league_id: int, tournament_id: int, request: Request, db: Session = Depends(get_db)):
    tournament = db.get(Tournament, tournament_id)
    matches = list(db.scalars(select(Match).where(Match.tournament_id == tournament_id).order_by(Match.round_number, Match.slot_number)))
    return templates.TemplateResponse("tournament_detail.html", {"request": request, "league_id": league_id, "tournament": tournament, "matches": matches})
