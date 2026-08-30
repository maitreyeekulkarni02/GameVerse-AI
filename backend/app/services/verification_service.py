from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.game import Game, GameStatus, VerificationStatus
from app.models.verification import Verification
from app.models.user import User
from app.schemas.verification import VerificationRequest


def get_or_create_verification(db: Session, game: Game) -> Verification:
    verification = db.query(Verification).filter(Verification.game_id == game.id).first()
    if verification:
        return verification
    verification = Verification(game_id=game.id, compatibility_score=game.compatibility_score)
    db.add(verification)
    db.commit()
    db.refresh(verification)
    return verification


def apply_verification_decision(
    db: Session, game: Game, verifier: User, payload: VerificationRequest
) -> Verification:
    if payload.decision not in ("verify", "reject"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid decision")

    verification = get_or_create_verification(db, game)
    verification.verifier_id = verifier.id
    verification.verifier_name = verifier.name
    verification.feedback = payload.feedback

    if payload.compatibility_score is not None:
        verification.compatibility_score = payload.compatibility_score
        game.compatibility_score = payload.compatibility_score

    if payload.decision == "verify":
        verification.decision = "VERIFIED"
        game.verification_status = VerificationStatus.VERIFIED
        game.status = GameStatus.VERIFIED
        game.supervisor_id = verifier.id
    else:
        verification.decision = "REJECTED"
        game.verification_status = VerificationStatus.REJECTED
        game.supervisor_id = verifier.id

    db.commit()
    db.refresh(verification)
    return verification
