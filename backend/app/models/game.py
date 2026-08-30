import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Float, Integer, DateTime, Enum as SAEnum, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import gen_uuid, utcnow


class GameStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    GENERATED = "GENERATED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    VERIFIED = "VERIFIED"


class VerificationStatus(str, enum.Enum):
    PENDING = "PENDING"
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"


class Game(Base):
    __tablename__ = "games"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    title: Mapped[str] = mapped_column(String, nullable=False)
    topic: Mapped[str] = mapped_column(String, nullable=False)
    prompt: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(String, default="")
    domain: Mapped[str] = mapped_column(String, default="education")
    world_name: Mapped[str] = mapped_column(String, default="")

    story_preview: Mapped[str] = mapped_column(String, default="")
    opening_scene: Mapped[str] = mapped_column(String, default="")
    ending_scene: Mapped[str] = mapped_column(String, default="")
    learning_objectives: Mapped[list] = mapped_column(JSON, default=list)

    difficulty: Mapped[str] = mapped_column(String, default="beginner")
    status: Mapped[GameStatus] = mapped_column(SAEnum(GameStatus), default=GameStatus.DRAFT)
    verification_status: Mapped[VerificationStatus] = mapped_column(
        SAEnum(VerificationStatus), default=VerificationStatus.PENDING
    )
    compatibility_score: Mapped[float] = mapped_column(Float, default=0.0)

    # Final challenge storage
    final_challenge: Mapped[dict] = mapped_column(JSON, default=dict)

    creator_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    supervisor_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("users.id"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    creator = relationship("User", back_populates="games_created", foreign_keys=[creator_id])
    chapters = relationship("Chapter", back_populates="game", order_by="Chapter.chapter_number",
                             cascade="all, delete-orphan")
    video = relationship("Video", back_populates="game", uselist=False, cascade="all, delete-orphan")
    verification = relationship("Verification", back_populates="game", uselist=False,
                                 cascade="all, delete-orphan")
