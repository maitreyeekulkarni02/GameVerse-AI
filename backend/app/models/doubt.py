import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import String, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.user import gen_uuid, utcnow


class DoubtStatus(str, enum.Enum):
    OPEN = "OPEN"
    ANSWERED = "ANSWERED"


class Doubt(Base):
    __tablename__ = "doubts"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    student_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    game_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("games.id"), nullable=True)
    chapter_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    question_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    message: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[DoubtStatus] = mapped_column(SAEnum(DoubtStatus), default=DoubtStatus.OPEN)

    answer: Mapped[str] = mapped_column(String, default="")
    answered_by: Mapped[Optional[str]] = mapped_column(String, ForeignKey("users.id"), nullable=True)
    answered_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
