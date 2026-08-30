from typing import List

from pydantic import BaseModel, ConfigDict


class QuestionOut(BaseModel):
    """Public-facing question payload. Note: correct_answer is withheld until answered."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    chapter_id: str | None = None
    question_text: str
    options: List[str]
    hint: str
    difficulty: str
    concept: str
    xp_reward: int


class AnswerRequest(BaseModel):
    question_id: str
    answer: str


class AnswerResponse(BaseModel):
    correct: bool
    explanation: str
    hint: str | None = None
    xp_earned: int
    mastery_change: float
    confidence_change: float
    chapter_completed: bool
    next_chapter_unlocked: bool
    world_event: str | None = None
    next_story: str | None = None
    new_player_level: int
    leveled_up: bool
    leaderboard_position: int
    retry_allowed: bool = True
    easier_retry_available: bool = False
