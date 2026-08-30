from datetime import datetime

from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import gen_uuid, utcnow


class Progress(Base):
    """Per-user, per-game progress record."""
    __tablename__ = "progress"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    game_id: Mapped[str] = mapped_column(String, ForeignKey("games.id"), nullable=False)
    topic: Mapped[str] = mapped_column(String, default="")

    current_chapter_number: Mapped[int] = mapped_column(Integer, default=1)
    completed_chapters: Mapped[list] = mapped_column(JSON, default=list)  # list of chapter_ids
    unlocked_chapters: Mapped[list] = mapped_column(JSON, default=list)  # list of chapter_ids

    correct_answers: Mapped[int] = mapped_column(Integer, default=0)
    incorrect_answers: Mapped[int] = mapped_column(Integer, default=0)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    response_history: Mapped[list] = mapped_column(JSON, default=list)

    weak_concepts: Mapped[list] = mapped_column(JSON, default=list)
    mastered_concepts: Mapped[list] = mapped_column(JSON, default=list)

    xp_earned: Mapped[int] = mapped_column(Integer, default=0)
    mastery: Mapped[float] = mapped_column(Float, default=0.0)
    confidence: Mapped[float] = mapped_column(Float, default=0.0)

    world_events: Mapped[list] = mapped_column(JSON, default=list)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)

    time_spent_seconds: Mapped[int] = mapped_column(Integer, default=0)
    last_played: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="progress_records")


class QuestionAttempt(Base):
    """Records every attempt at a question, used to prevent duplicate XP awards and for adaptive learning."""
    __tablename__ = "question_attempts"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    question_id: Mapped[str] = mapped_column(String, ForeignKey("questions.id"), nullable=False)
    game_id: Mapped[str] = mapped_column(String, ForeignKey("games.id"), nullable=False)
    chapter_id: Mapped[str] = mapped_column(String, nullable=True)

    submitted_answer: Mapped[str] = mapped_column(String, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    xp_awarded: Mapped[int] = mapped_column(Integer, default=0)
    awarded_full_xp: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
