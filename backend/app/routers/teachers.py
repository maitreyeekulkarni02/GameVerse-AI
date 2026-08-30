from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_teacher_or_trainer
from app.models.game import Game
from app.models.user import User
from app.schemas.game import GameOut, GameListItem
from app.schemas.doubt import DoubtOut
from app.models.doubt import Doubt

router = APIRouter(prefix="/api/teachers", tags=["Teacher Verification"])


@router.get(
    "/games", response_model=List[GameListItem],
    summary="List games pending/available for review",
    description="Teacher/trainer/admin only. List all generated games available for review, "
                "optionally filtered by verification status.",
)
def list_games_for_review(
    status_filter: str | None = None, db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher_or_trainer),
):
    query = db.query(Game)
    if status_filter:
        query = query.filter(Game.verification_status == status_filter.upper())
    games = query.order_by(Game.created_at.desc()).all()
    return [GameListItem.model_validate(g) for g in games]


@router.get(
    "/games/{game_id}", response_model=GameOut,
    summary="Review a single game",
    description="Teacher/trainer/admin only. Retrieve full game details, including chapters "
                "and final challenge, for review before verification.",
)
def review_game(
    game_id: str, db: Session = Depends(get_db), current_user: User = Depends(require_teacher_or_trainer)
):
    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return GameOut.model_validate(game)


@router.get(
    "/doubts", response_model=List[DoubtOut],
    summary="List student doubts",
    description="Teacher/trainer/admin only. List all doubts submitted by students, "
                "optionally filtered to only open ones.",
)
def list_doubts(
    open_only: bool = False, db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher_or_trainer),
):
    query = db.query(Doubt)
    if open_only:
        query = query.filter(Doubt.status == "OPEN")
    doubts = query.order_by(Doubt.created_at.desc()).all()
    return [DoubtOut.model_validate(d) for d in doubts]
