from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.game import Game
from app.models.video import Video
from app.models.user import User
from app.schemas.video import VideoOut
from app.services.video_generation_service import generate_video_for_game

router = APIRouter(tags=["Videos"])


@router.post(
    "/api/videos/generate/{game_id}", response_model=VideoOut,
    summary="(Re)generate the story video for a game",
    description="Generates (or regenerates) the short story-style explainer video "
                "specification for a game. Normally created automatically during game "
                "generation; this endpoint allows regeneration.",
)
def regenerate_video(game_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")

    chapters_data = [
        {
            "title": c.title, "story_text": c.story_text, "concept": c.concept,
        }
        for c in sorted(game.chapters, key=lambda c: c.chapter_number)
    ]

    existing = db.query(Video).filter(Video.game_id == game_id).first()
    if existing:
        db.delete(existing)
        db.commit()

    video = generate_video_for_game(db, game, chapters_data)
    return VideoOut.model_validate(video)


@router.get(
    "/api/videos/{video_id}", response_model=VideoOut,
    summary="Get a video by id",
    description="Retrieve a generated video specification by its id.",
)
def get_video(video_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")
    return VideoOut.model_validate(video)


@router.get(
    "/api/games/{game_id}/video", response_model=VideoOut,
    summary="Get the video for a game",
    description="Retrieve the story-style explainer video specification associated with a game. "
                "The game cannot start until this is available.",
)
def get_game_video(game_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    video = db.query(Video).filter(Video.game_id == game_id).first()
    if not video:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found for this game")
    return VideoOut.model_validate(video)
