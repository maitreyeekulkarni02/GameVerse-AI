from datetime import datetime

from sqlalchemy import String, Integer, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import gen_uuid, utcnow


class Question(Base):
    """A checkpoint question tied to a chapter (or a final-challenge question, chapter_id nullable)."""
    __tablename__ = "questions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    chapter_id: Mapped[str] = mapped_column(String, ForeignKey("chapters.id"), nullable=True)
    game_id: Mapped[str] = mapped_column(String, ForeignKey("games.id"), nullable=True)

    question_text: Mapped[str] = mapped_column(String, nullable=False)
    options: Mapped[list] = mapped_column(JSON, default=list)  # e.g. ["A) ...", "B) ..."]
    correct_answer: Mapped[str] = mapped_column(String, nullable=False)  # e.g. "B"
    explanation: Mapped[str] = mapped_column(String, default="")
    hint: Mapped[str] = mapped_column(String, default="")
    difficulty: Mapped[str] = mapped_column(String, default="beginner")
    concept: Mapped[str] = mapped_column(String, default="")
    xp_reward: Mapped[int] = mapped_column(Integer, default=100)
    is_final_challenge: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    chapter = relationship("Chapter", back_populates="questions")
