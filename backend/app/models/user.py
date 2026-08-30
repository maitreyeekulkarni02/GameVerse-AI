import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Float, Integer, DateTime, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def gen_uuid() -> str:
    return str(uuid.uuid4())


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class UserRole(str, enum.Enum):
    STUDENT = "STUDENT"
    TEACHER = "TEACHER"
    TRAINER = "TRAINER"
    CORPORATE_EMPLOYEE = "CORPORATE_EMPLOYEE"
    ADMIN = "ADMIN"


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[UserRole] = mapped_column(SAEnum(UserRole), default=UserRole.STUDENT, nullable=False)
    avatar: Mapped[str] = mapped_column(String, default="default_avatar.png")

    total_xp: Mapped[int] = mapped_column(Integer, default=0)
    player_level: Mapped[int] = mapped_column(Integer, default=1)
    mastery_score: Mapped[float] = mapped_column(Float, default=0.0)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    games_created = relationship("Game", back_populates="creator", foreign_keys="Game.creator_id")
    progress_records = relationship("Progress", back_populates="user")
    achievements = relationship("UserAchievement", back_populates="user")
