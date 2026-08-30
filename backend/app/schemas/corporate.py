from datetime import datetime
from typing import List, Dict, Any, Optional

from pydantic import BaseModel, ConfigDict

from app.models.corporate import CorporateDomain


class CorporateScenarioCreate(BaseModel):
    title: str
    domain: CorporateDomain
    description: str = ""
    learning_objectives: List[str] = []
    scenario: str = ""
    decision_points: List[Dict[str, Any]] = []
    questions: List[Dict[str, Any]] = []


class CorporateScenarioOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    domain: CorporateDomain
    description: str
    learning_objectives: List[str]
    scenario: str
    decision_points: List[Dict[str, Any]]
    questions: List[Dict[str, Any]]
    skill_assessment: Dict[str, Any]
    trainer_id: Optional[str]
    verification_status: str
    created_at: datetime


class CorporateAnswerRequest(BaseModel):
    question_id: str
    answer: str


class CorporateAnswerResponse(BaseModel):
    correct: bool
    explanation: str
    skill_score: float
    correct_count: int
    total_questions: int
    is_completed: bool


class CorporateVerifyRequest(BaseModel):
    decision: str  # "verify" or "reject"
    feedback: str = ""


class CorporateProgressOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    employee_id: str
    scenario_id: str
    correct_count: int
    total_questions: int
    skill_score: float
    is_completed: bool
