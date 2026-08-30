from datetime import datetime
from typing import Optional, List

from sqlalchemy import String, Integer, Float, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.user import gen_uuid, utcnow


class LearningEvent(Base):
    """Stores a detailed history of student learning interactions for vector memory retrieval."""
    __tablename__ = "learning_events"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    game_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    chapter_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    event_type: Mapped[str] = mapped_column(String, nullable=False)  # e.g., GAME_STARTED, QUESTION_ANSWERED, etc.
    question_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    correct: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    attempts: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    xp_earned: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mastery: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    concept: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    gameplay_type: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    
    # Store the 384-dimensional text-embedding vector (all-MiniLM-L6-v2) as JSON list of floats
    embedding: Mapped[Optional[List[float]]] = mapped_column(JSON, nullable=True)
    # Store text description used to generate the embedding
    text_content: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
