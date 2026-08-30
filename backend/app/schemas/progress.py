from datetime import datetime
from typing import List, Dict, Any

from pydantic import BaseModel, ConfigDict


class ProgressOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    game_id: str
    topic: str
    current_chapter_number: int
    completed_chapters: List[str]
    unlocked_chapters: List[str]
    correct_answers: int
    incorrect_answers: int
    attempt_count: int
    weak_concepts: List[str]
    mastered_concepts: List[str]
    xp_earned: int
    mastery: float
    confidence: float
    world_events: List[str]
    is_completed: bool
    time_spent_seconds: int
    last_played: datetime


class LevelInfo(BaseModel):
    level: int
    current_xp: int
    xp_for_next_level: int
    progress_percentage: float
