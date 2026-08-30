from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.models.progress import Progress
from app.models.chapter import Chapter
from app.models.user import User


def get_or_create_progress(db: Session, user_id: str, game_id: str, topic: str) -> Progress:
    progress = db.query(Progress).filter(Progress.user_id == user_id, Progress.game_id == game_id).first()
    if progress:
        return progress

    first_chapter = db.query(Chapter).filter(
        Chapter.game_id == game_id, Chapter.chapter_number == 1
    ).first()
    unlocked = [first_chapter.id] if first_chapter else []

    progress = Progress(
        user_id=user_id,
        game_id=game_id,
        topic=topic,
        current_chapter_number=1,
        completed_chapters=[],
        unlocked_chapters=unlocked,
        correct_answers=0,
        incorrect_answers=0,
        attempt_count=0,
        response_history=[],
        weak_concepts=[],
        mastered_concepts=[],
        xp_earned=0,
        mastery=0.0,
        confidence=0.0,
        world_events=[],
        is_completed=False,
        time_spent_seconds=0,
    )
    db.add(progress)
    db.commit()
    db.refresh(progress)
    return progress


def sync_user_aggregate_scores(db: Session, user: User) -> None:
    """Recompute the user's overall mastery_score / confidence_score as the
    average across all their game progress records."""
    records = db.query(Progress).filter(Progress.user_id == user.id).all()
    if not records:
        user.mastery_score = 0.0
        user.confidence_score = 0.0
        return
    user.mastery_score = round(sum(r.mastery for r in records) / len(records), 2)
    user.confidence_score = round(sum(r.confidence for r in records) / len(records), 2)
    db.commit()


def touch_last_played(progress: Progress) -> None:
    progress.last_played = datetime.now(timezone.utc)
