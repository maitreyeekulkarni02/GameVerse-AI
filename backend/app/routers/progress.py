from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.progress import Progress
from app.models.user import User
from app.schemas.progress import ProgressOut, LevelInfo
from app.services.xp_service import calculate_level

router = APIRouter(prefix="/api/progress", tags=["Progress"])


@router.get(
    "/me", response_model=List[ProgressOut],
    summary="Get my progress across all games",
    description="Return progress records (chapter completion, XP, mastery, confidence, "
                "weak/mastered concepts, world events) for every game the current user has played.",
)
def get_my_progress(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    records = db.query(Progress).filter(Progress.user_id == current_user.id).all()
    return [ProgressOut.model_validate(r) for r in records]


@router.get(
    "/games/{game_id}", response_model=ProgressOut,
    summary="Get my progress for a specific game",
    description="Return the current user's progress record for a single game.",
)
def get_progress_for_game(
    game_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    record = db.query(Progress).filter(
        Progress.user_id == current_user.id, Progress.game_id == game_id
    ).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No progress found for this game")
    return ProgressOut.model_validate(record)


@router.get(
    "/topics/{topic}", response_model=List[ProgressOut],
    summary="Get my progress for a topic",
    description="Return all progress records for games matching a given topic (case-insensitive).",
)
def get_progress_for_topic(
    topic: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    records = db.query(Progress).filter(
        Progress.user_id == current_user.id, Progress.topic.ilike(f"%{topic}%")
    ).all()
    return [ProgressOut.model_validate(r) for r in records]


@router.get(
    "/level", response_model=LevelInfo,
    summary="Get my level info",
    description="Return the current user's level, XP, XP required for next level, and progress percentage.",
)
def get_my_level(current_user: User = Depends(get_current_user)):
    return calculate_level(current_user.total_xp)
