from datetime import datetime
from typing import List, Dict, Any

from pydantic import BaseModel, ConfigDict

from app.models.video import VideoStatus


class VideoSceneOut(BaseModel):
    scene_number: int
    duration: int
    visual_description: str
    narration: str
    caption: str
    concept: str
    transition: str


class VideoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    game_id: str
    title: str
    duration_seconds: int
    script: str
    scenes: List[Dict[str, Any]]
    narration: str
    captions: List[str]
    status: VideoStatus
    provider: str
    video_url: str
    thumbnail_url: str
    created_at: datetime
