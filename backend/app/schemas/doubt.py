from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.doubt import DoubtStatus


class DoubtCreate(BaseModel):
    game_id: str | None = None
    chapter_id: str | None = None
    question_id: str | None = None
    message: str


class DoubtAnswerRequest(BaseModel):
    answer: str


class DoubtOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    student_id: str
    game_id: str | None
    chapter_id: str | None
    question_id: str | None
    message: str
    status: DoubtStatus
    answer: str
    answered_by: str | None
    answered_at: datetime | None
    created_at: datetime


class MentorExplainRequest(BaseModel):
    game_id: str
    chapter_id: str | None = None
    question_id: str | None = None
    message: str


class MentorExplainResponse(BaseModel):
    explanation: str
    related_concept: str | None = None
    source: str = "deterministic_mentor"
