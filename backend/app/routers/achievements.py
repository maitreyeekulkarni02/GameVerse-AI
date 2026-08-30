from typing import List

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.achievement import Achievement, UserAchievement
from app.models.user import User

router = APIRouter(prefix="/api/achievements", tags=["Achievements"])


class AchievementOut(BaseModel):
    code: str
    name: str
    description: str
    icon: str
    xp_bonus: int
    earned: bool
    earned_at: str | None = None


@router.get(
    "", response_model=List[AchievementOut],
    summary="List achievements",
    description="List the full achievement catalog, indicating which ones the current "
                "user has earned and when.",
)
def list_achievements(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    achievements = db.query(Achievement).all()
    earned = {
        ua.achievement_code: ua.earned_at
        for ua in db.query(UserAchievement).filter(UserAchievement.user_id == current_user.id).all()
    }
    result = []
    for a in achievements:
        result.append(AchievementOut(
            code=a.code, name=a.name, description=a.description, icon=a.icon, xp_bonus=a.xp_bonus,
            earned=a.code in earned,
            earned_at=earned[a.code].isoformat() if a.code in earned else None,
        ))
    return result
