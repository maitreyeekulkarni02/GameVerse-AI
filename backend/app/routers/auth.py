from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse
from app.schemas.user import UserOut
from app.services.auth_service import register_user, authenticate_user, build_token_for_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new GameVerse account. Supports STUDENT, TEACHER, TRAINER, "
                "CORPORATE_EMPLOYEE, and ADMIN roles. Returns a JWT access token.",
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    user = register_user(db, payload)
    token = build_token_for_user(user)
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post(
    "/login", response_model=TokenResponse,
    summary="Login",
    description="Authenticate with email and password, returning a JWT access token.",
)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    token = build_token_for_user(user)
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.get(
    "/me", response_model=UserOut,
    summary="Get current user",
    description="Return the profile of the currently authenticated user.",
)
def me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)
