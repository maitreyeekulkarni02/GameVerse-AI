from datetime import datetime
from typing import List, Dict, Any, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.game import GameStatus, VerificationStatus
from app.schemas.chapter import ChapterOut
from app.schemas.video import VideoOut


class GameGenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=3, max_length=300)
    user_id: Optional[str] = None  # optional: server also trusts the authenticated user
    difficulty: str = "beginner"
    domain: str = "education"


class GameOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    topic: str
    prompt: str
    description: str
    domain: str
    world_name: str
    story_preview: str
    opening_scene: str
    ending_scene: str
    learning_objectives: List[str]
    difficulty: str
    status: GameStatus
    verification_status: VerificationStatus
    compatibility_score: float
    final_challenge: Dict[str, Any]
    creator_id: str
    supervisor_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class GameGenerateResponse(BaseModel):
    game_id: str
    title: str
    topic: str
    description: str
    story_preview: str
    learning_objectives: List[str]
    video: VideoOut
    chapters: List[ChapterOut]
    final_challenge: Dict[str, Any]
    verification_status: VerificationStatus
    compatibility_score: float


class GameListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    topic: str
    status: GameStatus
    verification_status: VerificationStatus
    compatibility_score: float
    creator_id: str
    created_at: datetime
