import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Float, Integer, DateTime, ForeignKey, JSON, Enum as SAEnum, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import gen_uuid, utcnow


class CorporateDomain(str, enum.Enum):
    BANKING = "BANKING"
    CYBERSECURITY = "CYBERSECURITY"
    COMPLIANCE = "COMPLIANCE"
    HR = "HR"
    SALES = "SALES"
    CUSTOMER_SERVICE = "CUSTOMER_SERVICE"


class CorporateScenario(Base):
    __tablename__ = "corporate_scenarios"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    title: Mapped[str] = mapped_column(String, nullable=False)
    domain: Mapped[CorporateDomain] = mapped_column(SAEnum(CorporateDomain), nullable=False)
    description: Mapped[str] = mapped_column(String, default="")
    learning_objectives: Mapped[list] = mapped_column(JSON, default=list)

    scenario: Mapped[str] = mapped_column(String, default="")  # narrative text
    decision_points: Mapped[list] = mapped_column(JSON, default=list)
    questions: Mapped[list] = mapped_column(JSON, default=list)  # embedded question dicts
    skill_assessment: Mapped[dict] = mapped_column(JSON, default=dict)

    trainer_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("users.id"), nullable=True)
    verification_status: Mapped[str] = mapped_column(String, default="PENDING")

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)


class CorporateProgress(Base):
    """Employee progress against a corporate scenario."""
    __tablename__ = "corporate_progress"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    employee_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    scenario_id: Mapped[str] = mapped_column(String, ForeignKey("corporate_scenarios.id"), nullable=False)

    answers: Mapped[list] = mapped_column(JSON, default=list)
    correct_count: Mapped[int] = mapped_column(Integer, default=0)
    total_questions: Mapped[int] = mapped_column(Integer, default=0)
    skill_score: Mapped[float] = mapped_column(Float, default=0.0)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
