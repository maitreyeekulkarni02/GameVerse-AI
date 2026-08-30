from typing import List, Dict, Any

from pydantic import BaseModel, ConfigDict

from app.models.chapter import GameplayType
from app.schemas.question import QuestionOut


class ChapterOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    game_id: str
    chapter_number: int
    title: str
    story_text: str
    concept: str
    learning_objective: str
    mission: str
    gameplay_type: GameplayType
    gameplay_config: Dict[str, Any]
    world_event: str
    xp_reward: int
    difficulty: str
    is_unlocked: bool
    is_completed: bool
    questions: List[QuestionOut] = []
