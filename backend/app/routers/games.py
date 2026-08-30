from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.chapter import Chapter
from app.models.game import Game
from app.models.user import User
from app.schemas.chapter import ChapterOut
from app.schemas.game import GameOut, GameListItem
from app.schemas.question import AnswerRequest, AnswerResponse
from app.services import quiz_service

router = APIRouter(prefix="/api/games", tags=["Games"])


def _get_game_or_404(db: Session, game_id: str) -> Game:
    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return game


@router.get(
    "", response_model=List[GameListItem],
    summary="List games",
    description="List all generated games, optionally filtered by the current user's own creations.",
)
def list_games(
    mine_only: bool = False, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    query = db.query(Game)
    if mine_only:
        query = query.filter(Game.creator_id == current_user.id)
    games = query.order_by(Game.created_at.desc()).all()
    return [GameListItem.model_validate(g) for g in games]


@router.get(
    "/{game_id}", response_model=GameOut,
    summary="Get a game",
    description="Retrieve full details of a single generated game/adventure.",
)
def get_game(game_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    game = _get_game_or_404(db, game_id)
    return GameOut.model_validate(game)


@router.get(
    "/{game_id}/chapters", response_model=List[ChapterOut],
    summary="List chapters for a game",
    description="Return all chapters for a game in order, including their unlock/completion state "
                "and checkpoint questions (correct answers are withheld).",
)
def list_chapters(game_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _get_game_or_404(db, game_id)
    chapters = db.query(Chapter).filter(Chapter.game_id == game_id).order_by(Chapter.chapter_number).all()
    return [ChapterOut.model_validate(c) for c in chapters]


@router.get(
    "/{game_id}/chapters/{chapter_id}", response_model=ChapterOut,
    summary="Get a chapter",
    description="Retrieve a single chapter, its story text, mission, gameplay configuration, "
                "and checkpoint questions.",
)
def get_chapter(
    game_id: str, chapter_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    _get_game_or_404(db, game_id)
    chapter = db.query(Chapter).filter(Chapter.id == chapter_id, Chapter.game_id == game_id).first()
    if not chapter:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chapter not found")
    return ChapterOut.model_validate(chapter)


@router.post(
    "/{game_id}/chapters/{chapter_id}/answer", response_model=AnswerResponse,
    summary="Submit a checkpoint answer",
    description="Submit an answer to a chapter's checkpoint question. A correct answer awards XP, "
                "updates mastery/confidence, completes the chapter, unlocks the next chapter, "
                "triggers a world event, continues the story, updates the leaderboard, and checks "
                "achievements/level-up. A wrong answer returns an explanation and hint, and allows retry.",
)
def submit_answer(
    game_id: str, chapter_id: str, payload: AnswerRequest,
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user),
):
    game = _get_game_or_404(db, game_id)
    chapter = db.query(Chapter).filter(Chapter.id == chapter_id, Chapter.game_id == game_id).first()
    if not chapter:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chapter not found")

    return quiz_service.submit_chapter_answer(
        db, current_user, game, chapter, payload.question_id, payload.answer
    )


@router.get(
    "/{game_id}/final-challenge",
    summary="Get the final challenge",
    description="Retrieve the final challenge questions for a game (correct answers withheld). "
                "All chapters must be completed before it can be submitted.",
)
def get_final_challenge(game_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    game = _get_game_or_404(db, game_id)
    sanitized_questions = [
        {
            "id": q["id"],
            "question_text": q["question_text"],
            "options": q["options"],
            "concept": q.get("concept"),
            "difficulty": q.get("difficulty"),
        }
        for q in game.final_challenge.get("questions", [])
    ]
    return {
        "game_id": game.id,
        "questions": sanitized_questions,
        "passing_score": game.final_challenge.get("passing_score"),
        "bonus_xp": game.final_challenge.get("bonus_xp"),
    }


@router.post(
    "/{game_id}/final-challenge/answer", response_model=AnswerResponse,
    summary="Submit a final challenge answer",
    description="Submit an answer to one of the final challenge questions. Once all final "
                "challenge questions are answered correctly, the game is marked COMPLETED, "
                "bonus XP is awarded, and level-up/leaderboard/achievements are recalculated.",
)
def submit_final_challenge_answer(
    game_id: str, payload: AnswerRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    game = _get_game_or_404(db, game_id)
    return quiz_service.submit_final_challenge(db, current_user, game, payload.question_id, payload.answer)
