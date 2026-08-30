from typing import List

from pydantic import BaseModel


class LeaderboardEntry(BaseModel):
    rank: int
    user_id: str
    name: str
    avatar: str
    level: int
    xp: int
    mastery: float
    achievements_count: int
    movement: str  # "up", "down", "same", "new"


class LeaderboardResponse(BaseModel):
    entries: List[LeaderboardEntry]


class MyLeaderboardResponse(BaseModel):
    rank: int
    total_players: int
    movement: str
    xp: int
    level: int
    xp_to_next_rank: int | None = None
