import enum
from datetime import datetime

from sqlalchemy import String, Integer, Boolean, DateTime, Enum as SAEnum, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import gen_uuid, utcnow


class GameplayType(str, enum.Enum):
    EXPLORATION = "EXPLORATION"
    COLLECTION = "COLLECTION"
    MEMORY = "MEMORY"
    PUZZLE = "PUZZLE"
    DIALOGUE = "DIALOGUE"
    SCENARIO = "SCENARIO"
    BOSS_CHALLENGE = "BOSS_CHALLENGE"
    HOTSPOT = "HOTSPOT"


class Chapter(Base):
    __tablename__ = "chapters"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    game_id: Mapped[str] = mapped_column(String, ForeignKey("games.id"), nullable=False)
    chapter_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    story_text: Mapped[str] = mapped_column(String, default="")
    concept: Mapped[str] = mapped_column(String, nullable=False)
    learning_objective: Mapped[str] = mapped_column(String, default="")
    mission: Mapped[str] = mapped_column(String, default="")
    gameplay_type: Mapped[GameplayType] = mapped_column(SAEnum(GameplayType), default=GameplayType.EXPLORATION)
    gameplay_config: Mapped[dict] = mapped_column(JSON, default=dict)
    world_event: Mapped[str] = mapped_column(String, default="")
    xp_reward: Mapped[int] = mapped_column(Integer, default=100)
    difficulty: Mapped[str] = mapped_column(String, default="beginner")
    is_unlocked: Mapped[bool] = mapped_column(Boolean, default=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    game = relationship("Game", back_populates="chapters")
    questions = relationship("Question", back_populates="chapter", cascade="all, delete-orphan")
