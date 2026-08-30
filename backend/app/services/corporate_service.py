import uuid
from typing import Any, Dict, List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.corporate import CorporateScenario, CorporateProgress, CorporateDomain
from app.models.user import User
from app.schemas.corporate import CorporateScenarioCreate


def _q(text, options, correct, explanation, concept):
    return {
        "id": str(uuid.uuid4()),
        "question_text": text,
        "options": options,
        "correct_answer": correct,
        "explanation": explanation,
        "concept": concept,
    }


def build_banking_fraud_demo() -> Dict[str, Any]:
    """Build the required BANKING FRAUD DETECTION corporate demo scenario."""
    questions = [
        _q(
            "A customer's account shows five withdrawals of $9,900 each within one hour, just "
            "under the $10,000 reporting threshold. What does this pattern suggest?",
            ["A) Normal spending behavior", "B) Possible structuring to avoid reporting "
             "thresholds", "C) A currency conversion error", "D) A loyalty program bonus"],
            "B",
            "Multiple transactions just under a reporting threshold is a classic red flag for "
            "'structuring' -- deliberately splitting transactions to avoid detection.",
            "unusual transaction patterns",
        ),
        _q(
            "During a phone request to unlock a large wire transfer, the caller cannot answer "
            "the security questions on file. What should you do?",
            ["A) Proceed anyway since they know the account number", "B) Deny the request until "
             "identity is properly verified through approved channels", "C) Ask a coworker to "
             "approve it instead", "D) Approve half the amount as a compromise"],
            "B",
            "Proper identity verification is mandatory before processing sensitive requests; "
            "failing security questions should halt the transaction until identity is confirmed.",
            "identity verification",
        ),
        _q(
            "A newly opened account receives a large international wire transfer immediately "
            "followed by rapid withdrawals. Which risk indicator applies?",
            ["A) Low risk, new customers are always trustworthy", "B) High risk: rapid "
             "movement of funds through a new account is a common money-laundering pattern",
             "C) No risk, this is standard onboarding", "D) Risk only applies to old accounts"],
            "B",
            "Rapid in-and-out movement of large funds through a newly opened account is a "
            "well-known red flag for money laundering (a 'flow-through' account).",
            "risk indicators",
        ),
        _q(
            "You've confirmed several strong fraud indicators on a customer's account. What is "
            "the appropriate next step?",
            ["A) Ignore it since it's not your job", "B) Escalate to the fraud investigation "
             "team following your institution's escalation procedure", "C) Confront the "
             "customer directly yourself", "D) Freeze the account without documentation"],
            "B",
            "Confirmed fraud indicators should be escalated through proper internal channels "
            "to the fraud investigation team, with full documentation, rather than acted on unilaterally.",
            "appropriate escalation",
        ),
    ]
    decision_points = [
        {"title": "Transaction Pattern Review", "description": "Assess account activity for structuring."},
        {"title": "Identity Verification Call", "description": "Handle a high-risk phone verification request."},
        {"title": "New Account Risk Assessment", "description": "Evaluate a suspicious new-account flow."},
        {"title": "Escalation Decision", "description": "Decide how to escalate confirmed fraud indicators."},
    ]
    return {
        "title": "Banking Fraud Detection",
        "domain": CorporateDomain.BANKING,
        "description": "An interactive scenario where you investigate suspicious transactions "
                        "as part of a bank's fraud-monitoring team.",
        "learning_objectives": [
            "Recognize unusual transaction patterns",
            "Apply proper identity verification procedures",
            "Identify common money-laundering risk indicators",
            "Escalate confirmed fraud appropriately",
        ],
        "scenario": "You are a fraud-monitoring analyst at a regional bank. Over the course "
                    "of a single shift, several accounts trigger alerts. You must investigate "
                    "each one, decide whether it represents genuine fraud risk, and respond "
                    "according to your institution's procedures.",
        "decision_points": decision_points,
        "questions": questions,
        "skill_assessment": {"passing_score": 70, "max_score": 100},
    }


def seed_corporate_demo(db: Session) -> CorporateScenario:
    existing = db.query(CorporateScenario).filter(
        CorporateScenario.title == "Banking Fraud Detection"
    ).first()
    if existing:
        return existing

    data = build_banking_fraud_demo()
    scenario = CorporateScenario(
        title=data["title"],
        domain=data["domain"],
        description=data["description"],
        learning_objectives=data["learning_objectives"],
        scenario=data["scenario"],
        decision_points=data["decision_points"],
        questions=data["questions"],
        skill_assessment=data["skill_assessment"],
        verification_status="PENDING",
    )
    db.add(scenario)
    db.commit()
    db.refresh(scenario)
    return scenario


def create_scenario(db: Session, trainer: User, payload: CorporateScenarioCreate) -> CorporateScenario:
    for q in payload.questions:
        q.setdefault("id", str(uuid.uuid4()))
    scenario = CorporateScenario(
        title=payload.title,
        domain=payload.domain,
        description=payload.description,
        learning_objectives=payload.learning_objectives,
        scenario=payload.scenario,
        decision_points=payload.decision_points,
        questions=payload.questions,
        skill_assessment={"passing_score": 70, "max_score": 100},
        trainer_id=trainer.id,
        verification_status="PENDING",
    )
    db.add(scenario)
    db.commit()
    db.refresh(scenario)
    return scenario


def get_or_create_employee_progress(db: Session, employee_id: str, scenario_id: str) -> CorporateProgress:
    progress = db.query(CorporateProgress).filter(
        CorporateProgress.employee_id == employee_id, CorporateProgress.scenario_id == scenario_id
    ).first()
    if progress:
        return progress
    progress = CorporateProgress(
        employee_id=employee_id, scenario_id=scenario_id, answers=[],
        correct_count=0, total_questions=0, skill_score=0.0, is_completed=False,
    )
    db.add(progress)
    db.commit()
    db.refresh(progress)
    return progress


def submit_scenario_answer(
    db: Session, employee: User, scenario: CorporateScenario, question_id: str, answer: str
) -> Dict[str, Any]:
    question = next((q for q in scenario.questions if q["id"] == question_id), None)
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found in scenario")

    progress = get_or_create_employee_progress(db, employee.id, scenario.id)

    is_correct = answer.strip().upper() == question["correct_answer"].strip().upper()

    # Allow retry until answered correctly (mirrors the main game's retry-on-wrong behavior).
    # Once a question has been answered correctly, it is locked to prevent duplicate credit.
    prior = next((a for a in progress.answers if a["question_id"] == question_id), None)
    already_correct = bool(prior and prior.get("is_correct"))

    if not already_correct:
        remaining_answers = [a for a in progress.answers if a["question_id"] != question_id]
        remaining_answers.append({"question_id": question_id, "answer": answer, "is_correct": is_correct})
        progress.answers = remaining_answers

        progress.total_questions = len(scenario.questions)
        progress.correct_count = sum(1 for a in progress.answers if a["is_correct"])
        progress.skill_score = round((progress.correct_count / progress.total_questions) * 100, 2) \
            if progress.total_questions else 0.0
        answered_question_ids = {a["question_id"] for a in progress.answers}
        all_question_ids = {q["id"] for q in scenario.questions}
        if progress.correct_count == len(all_question_ids) and answered_question_ids >= all_question_ids:
            progress.is_completed = True

    db.commit()
    db.refresh(progress)

    return {
        "correct": is_correct,
        "explanation": question["explanation"],
        "skill_score": progress.skill_score,
        "correct_count": progress.correct_count,
        "total_questions": progress.total_questions,
        "is_completed": progress.is_completed,
    }


def verify_scenario(db: Session, scenario: CorporateScenario, trainer: User, decision: str, feedback: str) -> CorporateScenario:
    if decision not in ("verify", "reject"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid decision")
    scenario.verification_status = "VERIFIED" if decision == "verify" else "REJECTED"
    scenario.trainer_id = trainer.id
    db.commit()
    db.refresh(scenario)
    return scenario
