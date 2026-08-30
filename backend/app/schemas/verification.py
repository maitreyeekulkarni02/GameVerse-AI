from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class VerificationRequest(BaseModel):
    decision: Literal["verify", "reject"]
    feedback: str = ""
    compatibility_score: float | None = Field(default=None, ge=0, le=100)


class VerificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    game_id: str
    verifier_id: str | None
    verifier_name: str
    decision: str
    feedback: str
    compatibility_score: float
    created_at: datetime
    updated_at: datetime
