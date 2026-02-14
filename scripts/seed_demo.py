from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.league import League, LeagueMember, LeagueRole
from app.models.tournament import Registration, RegistrationStatus, Tournament
from app.models.user import User

engine = create_engine("postgresql+psycopg://postgres:postgres@localhost:5432/esports")

with Session(engine) as db:
    owner = User(email="owner@example.com", display_name="Owner", password_hash=get_password_hash("password123"))
    p1 = User(email="p1@example.com", display_name="Player1", password_hash=get_password_hash("password123"))
    p2 = User(email="p2@example.com", display_name="Player2", password_hash=get_password_hash("password123"))
    db.add_all([owner, p1, p2])
    db.flush()

    league = League(name="Demo League", description="A seeded demo league", owner_id=owner.id)
    db.add(league)
    db.flush()
    db.add_all([
        LeagueMember(league_id=league.id, user_id=owner.id, role=LeagueRole.owner),
        LeagueMember(league_id=league.id, user_id=p1.id, role=LeagueRole.participant),
        LeagueMember(league_id=league.id, user_id=p2.id, role=LeagueRole.participant),
    ])

    tournament = Tournament(league_id=league.id, name="Spring Cup", description="Seeded cup", auto_approve=True)
    db.add(tournament)
    db.flush()
    db.add_all([
        Registration(tournament_id=tournament.id, user_id=p1.id, status=RegistrationStatus.approved),
        Registration(tournament_id=tournament.id, user_id=p2.id, status=RegistrationStatus.approved),
    ])

    db.commit()

print("Seed data inserted.")
