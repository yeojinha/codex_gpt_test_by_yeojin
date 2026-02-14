from pydantic import BaseModel

from app.models.league import LeagueRole


class LeagueCreate(BaseModel):
    name: str
    description: str = ""


class LeagueUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class LeagueOut(BaseModel):
    id: int
    name: str
    description: str
    owner_id: int

    class Config:
        from_attributes = True


class MembershipOut(BaseModel):
    id: int
    league_id: int
    user_id: int
    role: LeagueRole

    class Config:
        from_attributes = True
