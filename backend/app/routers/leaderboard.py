from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.leaderboard import LeaderboardResponse, MyLeaderboardResponse
from app.services.leaderboard_service import get_leaderboard, get_my_leaderboard_position

router = APIRouter(prefix="/api/leaderboard", tags=["Leaderboard"])


@router.get(
    "", response_model=LeaderboardResponse,
    summary="Get the global leaderboard",
    description="Return the top players ranked by total XP, including level, mastery, "
                "achievement count, and rank movement since the last fetch.",
)
def leaderboard(limit: int = 50, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    entries = get_leaderboard(db, limit=limit)
    return LeaderboardResponse(entries=entries)


@router.get(
    "/me", response_model=MyLeaderboardResponse,
    summary="Get my leaderboard position",
    description="Return the current user's rank, total players, rank movement, and XP "
                "needed to overtake the next-ranked player.",
)
def my_leaderboard_position(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_my_leaderboard_position(db, current_user)
