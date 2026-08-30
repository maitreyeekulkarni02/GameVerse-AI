from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.doubt import Doubt, DoubtStatus
from app.models.question import Question
from app.models.chapter import Chapter
from app.models.game import Game
from app.models.user import User
from app.schemas.doubt import DoubtCreate, MentorExplainRequest, MentorExplainResponse


def create_doubt(db: Session, student: User, payload: DoubtCreate) -> Doubt:
    doubt = Doubt(
        student_id=student.id,
        game_id=payload.game_id,
        chapter_id=payload.chapter_id,
        question_id=payload.question_id,
        message=payload.message,
        status=DoubtStatus.OPEN,
    )
    db.add(doubt)
    db.commit()
    db.refresh(doubt)
    return doubt


def answer_doubt(db: Session, doubt_id: str, teacher: User, answer_text: str) -> Doubt:
    doubt = db.query(Doubt).filter(Doubt.id == doubt_id).first()
    if not doubt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Doubt not found")

    doubt.answer = answer_text
    doubt.status = DoubtStatus.ANSWERED
    doubt.answered_by = teacher.id
    doubt.answered_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(doubt)
    return doubt


def deterministic_mentor_explanation(db: Session, payload: MentorExplainRequest) -> MentorExplainResponse:
    """
    Produces a helpful, deterministic explanation using the actual chapter/
    question content already stored in the database -- no external AI API
    required. If AI_PROVIDER is configured, that could later replace this
    with a live model call using the same request contract.
    """
    game = db.query(Game).filter(Game.id == payload.game_id).first()
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")

    question: Optional[Question] = None
    if payload.question_id:
        question = db.query(Question).filter(Question.id == payload.question_id).first()

    chapter: Optional[Chapter] = None
    if payload.chapter_id:
        chapter = db.query(Chapter).filter(Chapter.id == payload.chapter_id).first()
    elif question and question.chapter_id:
        chapter = db.query(Chapter).filter(Chapter.id == question.chapter_id).first()

    if question:
        explanation = (
            f"Great question! Let's break down '{question.concept}' in the context of "
            f"{game.topic}. {question.explanation} "
            f"Remember: {question.hint}"
        )
        concept = question.concept
    elif chapter:
        explanation = (
            f"In this chapter, '{chapter.title}', you're exploring {chapter.concept}. "
            f"{chapter.learning_objective} Your mission is: {chapter.mission}"
        )
        concept = chapter.concept
    else:
        explanation = (
            f"This adventure, '{game.title}', is all about mastering {game.topic}. "
            f"{game.description} Try revisiting the story preview if you'd like a refresher: "
            f"{game.story_preview}"
        )
        concept = game.topic

    explanation += f" (Question asked: \"{payload.message.strip()}\")" if payload.message else ""

    return MentorExplainResponse(explanation=explanation, related_concept=concept)
