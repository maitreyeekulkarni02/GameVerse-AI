from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.video import Video
from app.schemas.chapter import ChapterOut
from app.schemas.game import GameGenerateRequest, GameGenerateResponse
from app.schemas.video import VideoOut
from app.services.game_generation_service import generate_game

router = APIRouter(prefix="/api/games", tags=["Generation"])


@router.post(
    "/generate", response_model=GameGenerateResponse, status_code=201,
    summary="Generate a complete learning adventure from a single prompt",
    description="The core GameVerse AI feature. Takes a single free-text prompt (e.g. "
                "'Teach me Machine Learning') and generates a complete gamified learning "
                "adventure: title, story preview, a short story-style explainer video "
                "specification, chapters with checkpoint questions, and a final challenge. "
                "Works fully offline using the DemoContentProvider unless an AI provider is "
                "configured via environment variables.",
)
def generate(
    payload: GameGenerateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    game = generate_game(db, current_user, payload.prompt, payload.difficulty, payload.domain)
    video = db.query(Video).filter(Video.game_id == game.id).first()

    return GameGenerateResponse(
        game_id=game.id,
        title=game.title,
        topic=game.topic,
        description=game.description,
        story_preview=game.story_preview,
        learning_objectives=game.learning_objectives,
        video=VideoOut.model_validate(video),
        chapters=[ChapterOut.model_validate(c) for c in game.chapters],
        final_challenge={
            "questions": [
                {
                    "id": q["id"],
                    "question_text": q["question_text"],
                    "options": q["options"],
                    "concept": q.get("concept"),
                }
                for q in game.final_challenge.get("questions", [])
            ],
            "passing_score": game.final_challenge.get("passing_score"),
            "bonus_xp": game.final_challenge.get("bonus_xp"),
        },
        verification_status=game.verification_status,
        compatibility_score=game.compatibility_score,
    )
