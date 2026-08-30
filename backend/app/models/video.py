import enum
from datetime import datetime

from sqlalchemy import String, Integer, DateTime, ForeignKey, JSON, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import gen_uuid, utcnow


class VideoStatus(str, enum.Enum):
    PROCESSING = "PROCESSING"
    GENERATED = "GENERATED"
    READY = "READY"
    FAILED = "FAILED"


class Video(Base):
    __tablename__ = "videos"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    game_id: Mapped[str] = mapped_column(String, ForeignKey("games.id"), unique=True, nullable=False)

    title: Mapped[str] = mapped_column(String, nullable=False)
    duration_seconds: Mapped[int] = mapped_column(Integer, default=60)
    script: Mapped[str] = mapped_column(String, default="")
    scenes: Mapped[list] = mapped_column(JSON, default=list)
    narration: Mapped[str] = mapped_column(String, default="")
    captions: Mapped[list] = mapped_column(JSON, default=list)

    status: Mapped[VideoStatus] = mapped_column(SAEnum(VideoStatus), default=VideoStatus.PROCESSING)
    provider: Mapped[str] = mapped_column(String, default="demo")
    video_url: Mapped[str] = mapped_column(String, default="")
    thumbnail_url: Mapped[str] = mapped_column(String, default="")

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    game = relationship("Game", back_populates="video")
