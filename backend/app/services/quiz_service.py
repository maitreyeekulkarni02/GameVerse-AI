"""
Core quiz / checkpoint-question flow: answer validation, XP, mastery,
confidence, chapter completion, chapter unlocking, world events, story
continuation, level-up, leaderboard, and achievements.

Implements a deterministic, rules-based adaptive learning system (no ML
infrastructure required).
"""
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.chapter import Chapter
from app.models.game import Game, GameStatus
from app.models.progress import Progress, QuestionAttempt
from app.models.question import Question
from app.models.user import User
from app.schemas.question import AnswerResponse
from app.services import achievement_service, progress_service
from app.services.xp_service import calculate_level, would_level_up
from app.services.leaderboard_service import get_my_leaderboard_position
from app.services.learning_event_service import record_learning_event

MASTERY_GAIN_CORRECT = 8.0
CONFIDENCE_GAIN_CORRECT = 6.0
CONFIDENCE_LOSS_INCORRECT = 4.0
MASTERY_LOSS_INCORRECT = 1.0
WEAK_CONCEPT_FAILURE_THRESHOLD = 2


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def _all_chapter_questions_answered_correctly(db: Session, user_id: str, chapter: Chapter) -> bool:
    question_ids = [q.id for q in chapter.questions]
    if not question_ids:
        return True
    for qid in question_ids:
        correct_attempt = db.query(QuestionAttempt).filter(
            QuestionAttempt.user_id == user_id,
            QuestionAttempt.question_id == qid,
            QuestionAttempt.is_correct == True,  # noqa: E712
        ).first()
        if not correct_attempt:
            return False
    return True


def submit_chapter_answer(
    db: Session, user: User, game: Game, chapter: Chapter, question_id: str, submitted_answer: str
) -> AnswerResponse:
    question = db.query(Question).filter(
        Question.id == question_id, Question.chapter_id == chapter.id
    ).first()
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found in this chapter")

    if not chapter.is_unlocked:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This chapter is locked")

    progress = progress_service.get_or_create_progress(db, user.id, game.id, game.topic)
    progress_service.touch_last_played(progress)

    is_correct = submitted_answer.strip().upper() == question.correct_answer.strip().upper()

    # Prevent duplicate XP: check if user already earned full XP for this question
    prior_full_xp_attempt = db.query(QuestionAttempt).filter(
        QuestionAttempt.user_id == user.id,
        QuestionAttempt.question_id == question.id,
        QuestionAttempt.awarded_full_xp == True,  # noqa: E712
    ).first()

    progress.attempt_count += 1
    xp_earned = 0
    mastery_change = 0.0
    confidence_change = 0.0
    world_event: Optional[str] = None
    next_story: Optional[str] = None
    chapter_completed = False
    next_chapter_unlocked = False
    easier_retry_available = False
    awarded_full_xp = False

    if is_correct:
        progress.correct_answers += 1
        mastery_change = MASTERY_GAIN_CORRECT
        confidence_change = CONFIDENCE_GAIN_CORRECT
        progress.mastery = _clamp(progress.mastery + mastery_change)
        progress.confidence = _clamp(progress.confidence + confidence_change)

        if not prior_full_xp_attempt:
            xp_earned = question.xp_reward
            awarded_full_xp = True
            progress.xp_earned += xp_earned
            user.total_xp += xp_earned

        if question.concept not in progress.mastered_concepts:
            progress.mastered_concepts = progress.mastered_concepts + [question.concept]
        if question.concept in progress.weak_concepts:
            progress.weak_concepts = [c for c in progress.weak_concepts if c != question.concept]

        # Record attempt BEFORE checking chapter completion so this attempt counts
        db.add(QuestionAttempt(
            user_id=user.id, question_id=question.id, game_id=game.id, chapter_id=chapter.id,
            submitted_answer=submitted_answer, is_correct=True, xp_awarded=xp_earned,
            awarded_full_xp=awarded_full_xp,
        ))
        db.flush()

        if _all_chapter_questions_answered_correctly(db, user.id, chapter):
            if not chapter.is_completed:
                chapter.is_completed = True
                chapter_completed = True
                if chapter.id not in progress.completed_chapters:
                    progress.completed_chapters = progress.completed_chapters + [chapter.id]
                world_event = chapter.world_event
                if world_event and world_event not in progress.world_events:
                    progress.world_events = progress.world_events + [world_event]

                next_chapter = db.query(Chapter).filter(
                    Chapter.game_id == game.id, Chapter.chapter_number == chapter.chapter_number + 1
                ).first()
                if next_chapter:
                    if not next_chapter.is_unlocked:
                        next_chapter.is_unlocked = True
                        next_chapter_unlocked = True
                        if next_chapter.id not in progress.unlocked_chapters:
                            progress.unlocked_chapters = progress.unlocked_chapters + [next_chapter.id]
                    next_story = next_chapter.story_text
                    progress.current_chapter_number = next_chapter.chapter_number
                else:
                    # Last chapter completed -> point toward the final challenge
                    next_story = game.ending_scene or "All chapters complete. The final challenge awaits."
                    if game.status == GameStatus.GENERATED or game.status == GameStatus.DRAFT:
                        game.status = GameStatus.IN_PROGRESS
            else:
                chapter_completed = True
    else:
        progress.incorrect_answers += 1
        confidence_change = -CONFIDENCE_LOSS_INCORRECT
        mastery_change = -MASTERY_LOSS_INCORRECT
        progress.confidence = _clamp(progress.confidence + confidence_change)
        progress.mastery = _clamp(progress.mastery + mastery_change)

        # Track weak concepts via failure count in response_history
        fail_count = sum(
            1 for r in progress.response_history
            if r.get("concept") == question.concept and not r.get("is_correct", True)
        ) + 1
        if fail_count >= WEAK_CONCEPT_FAILURE_THRESHOLD and question.concept not in progress.weak_concepts:
            progress.weak_concepts = progress.weak_concepts + [question.concept]
            easier_retry_available = True

        db.add(QuestionAttempt(
            user_id=user.id, question_id=question.id, game_id=game.id, chapter_id=chapter.id,
            submitted_answer=submitted_answer, is_correct=False, xp_awarded=0, awarded_full_xp=False,
        ))

    record_learning_event(
        db=db,
        user_id=user.id,
        game_id=game.id,
        chapter_id=chapter.id,
        event_type="QUESTION_ANSWERED",
        question_id=question.id,
        correct=is_correct,
        attempts=progress.attempt_count,
        xp_earned=xp_earned,
        mastery=progress.mastery,
        confidence=progress.confidence,
        concept=question.concept,
        gameplay_type=chapter.gameplay_type.value if hasattr(chapter.gameplay_type, "value") else str(chapter.gameplay_type),
    )

    progress.response_history = progress.response_history + [{
        "question_id": question.id,
        "concept": question.concept,
        "is_correct": is_correct,
        "submitted_answer": submitted_answer,
    }]

    game.status = GameStatus.IN_PROGRESS if game.status == GameStatus.GENERATED else game.status

    old_total_xp = user.total_xp - xp_earned
    level_info = calculate_level(user.total_xp)
    user.player_level = level_info.level

    progress_service.sync_user_aggregate_scores(db, user)
    db.commit()

    newly_awarded = achievement_service.check_and_award_achievements(db, user, game.topic)
    db.commit()

    # Recompute level-up using the FINAL total_xp (after any achievement bonus XP),
    # so a level crossed purely by an achievement bonus is still reported correctly.
    leveled_up = would_level_up(old_total_xp, user.total_xp)
    leaderboard_position = get_my_leaderboard_position(db, user).rank

    return AnswerResponse(
        correct=is_correct,
        explanation=question.explanation,
        hint=question.hint if not is_correct else None,
        xp_earned=xp_earned,
        mastery_change=mastery_change,
        confidence_change=confidence_change,
        chapter_completed=chapter_completed,
        next_chapter_unlocked=next_chapter_unlocked,
        world_event=world_event,
        next_story=next_story,
        new_player_level=user.player_level,
        leveled_up=leveled_up,
        leaderboard_position=leaderboard_position,
        retry_allowed=not is_correct,
        easier_retry_available=easier_retry_available,
    )


def submit_final_challenge(
    db: Session, user: User, game: Game, question_id: str, submitted_answer: str
) -> AnswerResponse:
    final_questions = game.final_challenge.get("questions", [])
    target = next((q for q in final_questions if q.get("id") == question_id), None)
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                             detail="Final challenge question not found")

    # Ensure all regular chapters are completed first
    incomplete = [c for c in game.chapters if not c.is_completed]
    if incomplete:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                             detail="Complete all chapters before attempting the final challenge")

    progress = progress_service.get_or_create_progress(db, user.id, game.id, game.topic)
    progress_service.touch_last_played(progress)

    is_correct = submitted_answer.strip().upper() == target["correct_answer"].strip().upper()
    xp_earned = 0
    mastery_change = 0.0
    confidence_change = 0.0

    if is_correct:
        xp_earned = target.get("xp_reward", 125)
        mastery_change = MASTERY_GAIN_CORRECT
        confidence_change = CONFIDENCE_GAIN_CORRECT
        progress.mastery = _clamp(progress.mastery + mastery_change)
        progress.confidence = _clamp(progress.confidence + confidence_change)
        progress.xp_earned += xp_earned
        user.total_xp += xp_earned
    else:
        confidence_change = -CONFIDENCE_LOSS_INCORRECT
        progress.confidence = _clamp(progress.confidence + confidence_change)

    progress.response_history = progress.response_history + [{
        "question_id": target["id"], "concept": target.get("concept", "final_challenge"),
        "is_correct": is_correct, "submitted_answer": submitted_answer, "final_challenge": True,
    }]

    game_completed = False
    bonus_xp = 0
    if is_correct:
        correct_final_answers = [
            r for r in progress.response_history
            if r.get("final_challenge") and r.get("is_correct")
        ]
        distinct_correct_qids = {r["question_id"] for r in correct_final_answers}
        all_final_qids = {q["id"] for q in final_questions}
        if distinct_correct_qids >= all_final_qids and game.status != GameStatus.COMPLETED:
            game.status = GameStatus.COMPLETED
            game_completed = True
            bonus_xp = game.final_challenge.get("bonus_xp", 500)
            user.total_xp += bonus_xp
            progress.xp_earned += bonus_xp
            progress.is_completed = True
            progress.mastery = 100.0

    old_total_xp = user.total_xp - xp_earned - bonus_xp
    level_info = calculate_level(user.total_xp)
    user.player_level = level_info.level

    progress_service.sync_user_aggregate_scores(db, user)
    db.commit()

    newly_awarded = achievement_service.check_and_award_achievements(db, user, game.topic)
    db.commit()

    # Recompute level-up using the FINAL total_xp (after any achievement bonus XP).
    leveled_up = would_level_up(old_total_xp, user.total_xp)
    leaderboard_position = get_my_leaderboard_position(db, user).rank

    return AnswerResponse(
        correct=is_correct,
        explanation=target["explanation"],
        hint=target.get("hint") if not is_correct else None,
        xp_earned=xp_earned + bonus_xp,
        mastery_change=mastery_change,
        confidence_change=confidence_change,
        chapter_completed=False,
        next_chapter_unlocked=False,
        world_event="TOPIC_MASTERED" if game_completed else None,
        next_story=game.ending_scene if game_completed else None,
        new_player_level=user.player_level,
        leveled_up=leveled_up,
        leaderboard_position=leaderboard_position,
        retry_allowed=not is_correct,
        easier_retry_available=False,
    )
