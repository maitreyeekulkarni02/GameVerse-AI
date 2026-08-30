from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_teacher_or_trainer, require_corporate
from app.models.achievement import UserAchievement, Achievement
from app.models.corporate import CorporateProgress, CorporateScenario
from app.models.doubt import Doubt, DoubtStatus
from app.models.game import Game, VerificationStatus
from app.models.progress import Progress
from app.models.user import User, UserRole
from app.schemas.game import GameListItem
from app.schemas.user import UserOut
from app.services.leaderboard_service import get_my_leaderboard_position
from app.services.xp_service import calculate_level
from app.routers.analytics import _weak_concepts_summary

router = APIRouter(prefix="/api/dashboard", tags=["Dashboards"])


@router.get(
    "/student",
    summary="Student dashboard",
    description="Returns everything a student's home dashboard needs in one call: profile, "
                "level/XP progress, recent and active games, mastery, confidence, achievements, "
                "and leaderboard rank.",
)
def student_dashboard(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    records = db.query(Progress).filter(Progress.user_id == current_user.id).order_by(
        Progress.last_played.desc()
    ).all()
    active_games = [r for r in records if not r.is_completed]
    recent_games = records[:5]

    game_ids = [r.game_id for r in recent_games]
    games_by_id = {g.id: g for g in db.query(Game).filter(Game.id.in_(game_ids)).all()} if game_ids else {}

    achievements = db.query(UserAchievement).filter(UserAchievement.user_id == current_user.id).all()
    level_info = calculate_level(current_user.total_xp)
    leaderboard_position = get_my_leaderboard_position(db, current_user)

    return {
        "profile": UserOut.model_validate(current_user),
        "level": level_info,
        "recent_games": [
            {
                "game_id": r.game_id,
                "title": games_by_id[r.game_id].title if r.game_id in games_by_id else "",
                "topic": r.topic,
                "mastery": r.mastery,
                "confidence": r.confidence,
                "is_completed": r.is_completed,
                "last_played": r.last_played,
            }
            for r in recent_games
        ],
        "active_games": [{"game_id": r.game_id, "topic": r.topic, "current_chapter_number": r.current_chapter_number}
                          for r in active_games],
        "mastery": current_user.mastery_score,
        "confidence": current_user.confidence_score,
        "achievements": [
            {"code": a.achievement_code, "earned_at": a.earned_at} for a in achievements
        ],
        "leaderboard_rank": leaderboard_position,
    }


@router.get(
    "/teacher",
    summary="Teacher dashboard",
    description="Teacher/trainer/admin only. Returns verified/pending games, student "
                "statistics, open doubts, weak concepts, and summary analytics.",
)
def teacher_dashboard(db: Session = Depends(get_db), current_user: User = Depends(require_teacher_or_trainer)):
    verified_games = db.query(Game).filter(Game.verification_status == VerificationStatus.VERIFIED).all()
    pending_games = db.query(Game).filter(Game.verification_status == VerificationStatus.PENDING).all()
    students = db.query(User).filter(User.role == UserRole.STUDENT).all()
    open_doubts = db.query(Doubt).filter(Doubt.status == DoubtStatus.OPEN).all()
    records = db.query(Progress).all()

    return {
        "verified_games": [GameListItem.model_validate(g) for g in verified_games],
        "pending_games": [GameListItem.model_validate(g) for g in pending_games],
        "student_statistics": {
            "total_students": len(students),
            "average_mastery": round(sum(s.mastery_score for s in students) / len(students), 2)
            if students else 0.0,
            "average_confidence": round(sum(s.confidence_score for s in students) / len(students), 2)
            if students else 0.0,
        },
        "open_doubts_count": len(open_doubts),
        "open_doubts": [
            {"id": d.id, "student_id": d.student_id, "message": d.message, "created_at": d.created_at}
            for d in open_doubts[:10]
        ],
        "weak_concepts": _weak_concepts_summary(records),
    }


@router.get(
    "/corporate",
    summary="Corporate dashboard",
    description="Corporate employee/trainer/admin only. Returns assigned scenarios, skill "
                "scores, completion status, team statistics, and trainer verification status.",
)
def corporate_dashboard(db: Session = Depends(get_db), current_user: User = Depends(require_corporate)):
    scenarios = db.query(CorporateScenario).all()

    if current_user.role == UserRole.CORPORATE_EMPLOYEE:
        my_progress = db.query(CorporateProgress).filter(
            CorporateProgress.employee_id == current_user.id
        ).all()
        return {
            "assigned_scenarios": [
                {"scenario_id": s.id, "title": s.title, "domain": s.domain,
                 "verification_status": s.verification_status}
                for s in scenarios
            ],
            "skill_scores": [
                {"scenario_id": p.scenario_id, "skill_score": p.skill_score, "is_completed": p.is_completed}
                for p in my_progress
            ],
            "completion": {
                "completed": len([p for p in my_progress if p.is_completed]),
                "total_attempted": len(my_progress),
            },
        }

    # Trainer/admin view: team-wide statistics
    all_progress = db.query(CorporateProgress).all()
    return {
        "assigned_scenarios": [
            {"scenario_id": s.id, "title": s.title, "domain": s.domain,
             "verification_status": s.verification_status}
            for s in scenarios
        ],
        "team_statistics": {
            "total_employees_participated": len({p.employee_id for p in all_progress}),
            "average_skill_score": round(sum(p.skill_score for p in all_progress) / len(all_progress), 2)
            if all_progress else 0.0,
            "completed_count": len([p for p in all_progress if p.is_completed]),
        },
        "trainer_verification": [
            {"scenario_id": s.id, "title": s.title, "verification_status": s.verification_status}
            for s in scenarios
        ],
    }
