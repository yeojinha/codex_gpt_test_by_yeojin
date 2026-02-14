from pydantic import BaseModel

from app.models.tournament import MatchStatus, RegistrationStatus, RegistrationType


class TournamentCreate(BaseModel):
    name: str
    description: str = ""
    auto_approve: bool = True
    registration_type: RegistrationType = RegistrationType.participant


class TournamentUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    auto_approve: bool | None = None
    status: str | None = None


class TournamentOut(BaseModel):
    id: int
    league_id: int
    name: str
    description: str
    auto_approve: bool
    registration_type: RegistrationType
    status: str

    class Config:
        from_attributes = True


class RegistrationCreate(BaseModel):
    team_name: str | None = None


class RegistrationOut(BaseModel):
    id: int
    tournament_id: int
    user_id: int
    team_name: str | None
    status: RegistrationStatus

    class Config:
        from_attributes = True


class MatchOut(BaseModel):
    id: int
    tournament_id: int
    round_number: int
    slot_number: int
    participant_a_id: int | None
    participant_b_id: int | None
    score_a: int | None
    score_b: int | None
    winner_id: int | None
    status: MatchStatus

    class Config:
        from_attributes = True


class ScoreSubmission(BaseModel):
    score_a: int
    score_b: int
