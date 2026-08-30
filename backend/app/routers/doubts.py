from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_teacher_or_trainer
from app.models.doubt import Doubt
from app.models.user import User
from app.schemas.doubt import (
    DoubtCreate, DoubtOut, DoubtAnswerRequest, MentorExplainRequest, MentorExplainResponse,
)
from app.services.doubt_service import create_doubt, answer_doubt, deterministic_mentor_explanation

router = APIRouter(tags=["Doubts & Mentor"])


@router.post(
    "/api/doubts", response_model=DoubtOut, status_code=status.HTTP_201_CREATED,
    summary="Submit a doubt",
    description="Students submit a question/doubt tied to a game, chapter, or checkpoint question.",
)
def submit_doubt(payload: DoubtCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return DoubtOut.model_validate(create_doubt(db, current_user, payload))


@router.get(
    "/api/doubts/me", response_model=list[DoubtOut],
    summary="List my doubts",
    description="List all doubts submitted by the current user.",
)
def list_my_doubts(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    doubts = db.query(Doubt).filter(Doubt.student_id == current_user.id).order_by(Doubt.created_at.desc()).all()
    return [DoubtOut.model_validate(d) for d in doubts]


@router.post(
    "/api/doubts/{doubt_id}/answer", response_model=DoubtOut,
    summary="Answer a doubt",
    description="Teacher/trainer/admin only. Answer an open student doubt.",
)
def answer_doubt_endpoint(
    doubt_id: str, payload: DoubtAnswerRequest, db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher_or_trainer),
):
    return DoubtOut.model_validate(answer_doubt(db, doubt_id, current_user, payload.answer))


@router.post(
    "/api/mentor/explain", response_model=MentorExplainResponse,
    summary="AI Mentor explanation",
    description="Returns a deterministic, content-grounded explanation for a chapter/question, "
                "with no external AI API required. If an AI provider is later configured, it can "
                "transparently replace this implementation using the same request contract.",
)
def mentor_explain(payload: MentorExplainRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return deterministic_mentor_explanation(db, payload)
