from datetime import datetime
from typing import Optional

from sqlalchemy import String, Float, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import gen_uuid, utcnow


class Verification(Base):
    """Teacher/trainer verification record for a game."""
    __tablename__ = "verifications"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    game_id: Mapped[str] = mapped_column(String, ForeignKey("games.id"), nullable=False, unique=True)
    verifier_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("users.id"), nullable=True)
    verifier_name: Mapped[str] = mapped_column(String, default="")

    decision: Mapped[str] = mapped_column(String, default="PENDING")  # PENDING / VERIFIED / REJECTED
    feedback: Mapped[str] = mapped_column(String, default="")
    compatibility_score: Mapped[float] = mapped_column(Float, default=0.0)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    game = relationship("Game", back_populates="verification")
