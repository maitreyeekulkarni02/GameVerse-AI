from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.user import UserOut, UserUpdate

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get(
    "/me", response_model=UserOut,
    summary="Get my profile",
    description="Return the authenticated user's full profile including XP, level, mastery, and confidence.",
)
def get_my_profile(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)


@router.patch(
    "/me", response_model=UserOut,
    summary="Update my profile",
    description="Update editable profile fields (name, avatar) for the authenticated user.",
)
def update_my_profile(
    payload: UserUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    if payload.name is not None:
        current_user.name = payload.name
    if payload.avatar is not None:
        current_user.avatar = payload.avatar
    db.commit()
    db.refresh(current_user)
    return UserOut.model_validate(current_user)
