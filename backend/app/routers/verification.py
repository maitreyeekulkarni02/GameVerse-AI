from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_teacher_or_trainer
from app.models.game import Game
from app.models.user import User
from app.schemas.verification import VerificationRequest, VerificationOut
from app.services.verification_service import apply_verification_decision

router = APIRouter(prefix="/api/games", tags=["Verification"])


@router.post(
    "/{game_id}/verify", response_model=VerificationOut,
    summary="Verify a game",
    description="Teacher/trainer/admin only. Mark a generated game as a "
                "'VERIFIED LEARNING EXPERIENCE', optionally adjusting the compatibility score "
                "and leaving feedback.",
)
def verify_game(
    game_id: str, payload: VerificationRequest, db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher_or_trainer),
):
    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    payload.decision = "verify"
    verification = apply_verification_decision(db, game, current_user, payload)
    return VerificationOut.model_validate(verification)


@router.post(
    "/{game_id}/reject", response_model=VerificationOut,
    summary="Reject a game",
    description="Teacher/trainer/admin only. Reject a generated game, leaving feedback "
                "explaining why it did not meet verification standards.",
)
def reject_game(
    game_id: str, payload: VerificationRequest, db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher_or_trainer),
):
    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    payload.decision = "reject"
    verification = apply_verification_decision(db, game, current_user, payload)
    return VerificationOut.model_validate(verification)
