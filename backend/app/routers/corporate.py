from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_trainer, require_corporate
from app.models.corporate import CorporateScenario, CorporateProgress
from app.models.user import User
from app.schemas.corporate import (
    CorporateScenarioCreate, CorporateScenarioOut, CorporateAnswerRequest, CorporateAnswerResponse,
    CorporateVerifyRequest, CorporateProgressOut,
)
from app.services import corporate_service

router = APIRouter(prefix="/api/corporate", tags=["Corporate"])


def _get_scenario_or_404(db: Session, scenario_id: str) -> CorporateScenario:
    scenario = db.query(CorporateScenario).filter(CorporateScenario.id == scenario_id).first()
    if not scenario:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scenario not found")
    return scenario


@router.post(
    "/scenarios", response_model=CorporateScenarioOut, status_code=status.HTTP_201_CREATED,
    summary="Create a corporate scenario",
    description="Trainer/admin only. Create a new scenario-based corporate training module "
                "(e.g. banking fraud detection, compliance, HR, sales).",
)
def create_scenario(
    payload: CorporateScenarioCreate, db: Session = Depends(get_db), current_user: User = Depends(require_trainer)
):
    return CorporateScenarioOut.model_validate(corporate_service.create_scenario(db, current_user, payload))


@router.get(
    "/scenarios", response_model=List[CorporateScenarioOut],
    summary="List corporate scenarios",
    description="List all available corporate training scenarios.",
)
def list_scenarios(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    scenarios = db.query(CorporateScenario).order_by(CorporateScenario.created_at.desc()).all()
    return [CorporateScenarioOut.model_validate(s) for s in scenarios]


@router.get(
    "/scenarios/{scenario_id}", response_model=CorporateScenarioOut,
    summary="Get a corporate scenario",
    description="Retrieve full detail of a single corporate training scenario, including "
                "the narrative, decision points, and questions.",
)
def get_scenario(scenario_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return CorporateScenarioOut.model_validate(_get_scenario_or_404(db, scenario_id))


@router.post(
    "/scenarios/{scenario_id}/answer", response_model=CorporateAnswerResponse,
    summary="Answer a scenario decision-point question",
    description="Corporate employee/trainer/admin only. Submit an answer to one of the "
                "scenario's decision-point questions. Tracks correctness, running skill "
                "score, and completion.",
)
def answer_scenario(
    scenario_id: str, payload: CorporateAnswerRequest, db: Session = Depends(get_db),
    current_user: User = Depends(require_corporate),
):
    scenario = _get_scenario_or_404(db, scenario_id)
    result = corporate_service.submit_scenario_answer(db, current_user, scenario, payload.question_id, payload.answer)
    return CorporateAnswerResponse(**result)


@router.get(
    "/employees/{employee_id}/progress", response_model=List[CorporateProgressOut],
    summary="Get an employee's corporate progress",
    description="Trainer/admin only. View a specific employee's progress across all "
                "corporate scenarios.",
)
def employee_progress(
    employee_id: str, db: Session = Depends(get_db), current_user: User = Depends(require_trainer)
):
    records = db.query(CorporateProgress).filter(CorporateProgress.employee_id == employee_id).all()
    return [CorporateProgressOut.model_validate(r) for r in records]


@router.get(
    "/analytics",
    summary="Corporate analytics",
    description="Trainer/admin only. Aggregate analytics across all corporate scenarios "
                "and employees: average skill score, completion rate, and per-scenario breakdown.",
)
def corporate_analytics(db: Session = Depends(get_db), current_user: User = Depends(require_trainer)):
    scenarios = db.query(CorporateScenario).all()
    all_progress = db.query(CorporateProgress).all()

    total_employees = len({p.employee_id for p in all_progress})
    completed = [p for p in all_progress if p.is_completed]
    avg_skill_score = round(sum(p.skill_score for p in all_progress) / len(all_progress), 2) if all_progress else 0.0
    completion_rate = round((len(completed) / len(all_progress)) * 100, 2) if all_progress else 0.0

    per_scenario = []
    for s in scenarios:
        s_progress = [p for p in all_progress if p.scenario_id == s.id]
        per_scenario.append({
            "scenario_id": s.id,
            "title": s.title,
            "domain": s.domain,
            "employees_attempted": len(s_progress),
            "average_skill_score": round(sum(p.skill_score for p in s_progress) / len(s_progress), 2)
            if s_progress else 0.0,
            "verification_status": s.verification_status,
        })

    return {
        "total_scenarios": len(scenarios),
        "total_employees_participated": total_employees,
        "average_skill_score": avg_skill_score,
        "completion_rate": completion_rate,
        "per_scenario": per_scenario,
    }


@router.post(
    "/scenarios/{scenario_id}/verify", response_model=CorporateScenarioOut,
    summary="Verify or reject a corporate scenario",
    description="Trainer/admin only. Verify or reject a corporate training scenario after review.",
)
def verify_scenario(
    scenario_id: str, payload: CorporateVerifyRequest, db: Session = Depends(get_db),
    current_user: User = Depends(require_trainer),
):
    scenario = _get_scenario_or_404(db, scenario_id)
    updated = corporate_service.verify_scenario(db, scenario, current_user, payload.decision, payload.feedback)
    return CorporateScenarioOut.model_validate(updated)
