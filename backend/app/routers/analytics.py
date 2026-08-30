from collections import Counter
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_teacher_or_trainer
from app.models.game import Game
from app.models.progress import Progress
from app.models.user import User, UserRole

router = APIRouter(prefix="/api/analytics", tags=["Teacher Analytics"])


def _weak_concepts_summary(records: List[Progress], top_n: int = 5) -> List[dict]:
    counter: Counter = Counter()
    for r in records:
        counter.update(r.weak_concepts)
    return [{"concept": c, "students_struggling": n} for c, n in counter.most_common(top_n)]


@router.get(
    "/class",
    summary="Class-wide analytics",
    description="Teacher/trainer/admin only. Aggregate analytics across all students: "
                "average score, average mastery, average confidence, completion rate, "
                "weak concepts, quiz accuracy, students needing help, and engagement.",
)
def class_analytics(db: Session = Depends(get_db), current_user: User = Depends(require_teacher_or_trainer)):
    students = db.query(User).filter(User.role == UserRole.STUDENT).all()
    records = db.query(Progress).all()

    total_attempts = sum(r.correct_answers + r.incorrect_answers for r in records)
    total_correct = sum(r.correct_answers for r in records)
    quiz_accuracy = round((total_correct / total_attempts) * 100, 2) if total_attempts else 0.0

    completed = [r for r in records if r.is_completed]
    completion_rate = round((len(completed) / len(records)) * 100, 2) if records else 0.0

    avg_score = round(sum(u.total_xp for u in students) / len(students), 2) if students else 0.0
    avg_mastery = round(sum(u.mastery_score for u in students) / len(students), 2) if students else 0.0
    avg_confidence = round(sum(u.confidence_score for u in students) / len(students), 2) if students else 0.0

    students_needing_help = [
        {"student_id": u.id, "name": u.name, "mastery_score": u.mastery_score,
         "confidence_score": u.confidence_score}
        for u in students if u.mastery_score < 50 or u.confidence_score < 50
    ]

    engagement = [
        {"student_id": u.id, "name": u.name, "games_played": len([r for r in records if r.user_id == u.id])}
        for u in students
    ]

    return {
        "total_students": len(students),
        "average_score": avg_score,
        "average_mastery": avg_mastery,
        "average_confidence": avg_confidence,
        "completion_rate": completion_rate,
        "quiz_accuracy": quiz_accuracy,
        "weak_concepts": _weak_concepts_summary(records),
        "students_needing_help": students_needing_help,
        "engagement": engagement,
    }


@router.get(
    "/games/{game_id}",
    summary="Per-game analytics",
    description="Teacher/trainer/admin only. Analytics for a specific game: player count, "
                "average mastery/confidence, completion rate, quiz accuracy, and weak concepts.",
)
def game_analytics(game_id: str, db: Session = Depends(get_db), current_user: User = Depends(require_teacher_or_trainer)):
    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")

    records = db.query(Progress).filter(Progress.game_id == game_id).all()
    total_attempts = sum(r.correct_answers + r.incorrect_answers for r in records)
    total_correct = sum(r.correct_answers for r in records)
    quiz_accuracy = round((total_correct / total_attempts) * 100, 2) if total_attempts else 0.0
    completed = [r for r in records if r.is_completed]
    completion_rate = round((len(completed) / len(records)) * 100, 2) if records else 0.0

    return {
        "game_id": game.id,
        "title": game.title,
        "players": len(records),
        "average_mastery": round(sum(r.mastery for r in records) / len(records), 2) if records else 0.0,
        "average_confidence": round(sum(r.confidence for r in records) / len(records), 2) if records else 0.0,
        "completion_rate": completion_rate,
        "quiz_accuracy": quiz_accuracy,
        "weak_concepts": _weak_concepts_summary(records),
        "compatibility_score": game.compatibility_score,
        "verification_status": game.verification_status,
    }


@router.get(
    "/students/{student_id}",
    summary="Per-student analytics",
    description="Teacher/trainer/admin only. Detailed analytics for a single student: "
                "XP, level, mastery, confidence, per-game progress, and weak concepts.",
)
def student_analytics(student_id: str, db: Session = Depends(get_db), current_user: User = Depends(require_teacher_or_trainer)):
    student = db.query(User).filter(User.id == student_id).first()
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

    records = db.query(Progress).filter(Progress.user_id == student_id).all()
    total_attempts = sum(r.correct_answers + r.incorrect_answers for r in records)
    total_correct = sum(r.correct_answers for r in records)
    quiz_accuracy = round((total_correct / total_attempts) * 100, 2) if total_attempts else 0.0

    return {
        "student_id": student.id,
        "name": student.name,
        "total_xp": student.total_xp,
        "player_level": student.player_level,
        "mastery_score": student.mastery_score,
        "confidence_score": student.confidence_score,
        "games_played": len(records),
        "games_completed": len([r for r in records if r.is_completed]),
        "quiz_accuracy": quiz_accuracy,
        "weak_concepts": _weak_concepts_summary(records),
        "per_game_progress": [
            {"game_id": r.game_id, "topic": r.topic, "mastery": r.mastery, "confidence": r.confidence,
             "is_completed": r.is_completed}
            for r in records
        ],
    }
