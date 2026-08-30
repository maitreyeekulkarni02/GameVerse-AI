"""
Achievement catalog and condition-checking logic. Achievements are awarded
only when their real trigger conditions are met (never arbitrarily).
"""
from typing import List
from sqlalchemy.orm import Session

from app.models.achievement import Achievement, UserAchievement
from app.models.progress import Progress, QuestionAttempt
from app.models.user import User
from app.services.xp_service import calculate_level

ACHIEVEMENT_CATALOG = [
    {"code": "FIRST_ADVENTURE", "name": "First Adventure",
     "description": "Started your very first GameVerse adventure.", "icon": "map", "xp_bonus": 50},
    {"code": "FIRST_CORRECT_ANSWER", "name": "First Correct Answer",
     "description": "Answered your first checkpoint question correctly.", "icon": "check", "xp_bonus": 25},
    {"code": "TOPIC_MASTER", "name": "Topic Master",
     "description": "Reached 100% mastery in a topic.", "icon": "crown", "xp_bonus": 200},
    {"code": "STREAK_STARTER", "name": "Streak Starter",
     "description": "Answered 3 questions correctly in a row.", "icon": "flame", "xp_bonus": 75},
    {"code": "QUIZ_MASTER", "name": "Quiz Master",
     "description": "Answered 25 questions correctly across all games.", "icon": "medal", "xp_bonus": 150},
    {"code": "GAME_EXPLORER", "name": "Game Explorer",
     "description": "Generated 3 different adventures.", "icon": "compass", "xp_bonus": 100},
    {"code": "LEVEL_UP", "name": "Rising Star",
     "description": "Reached player level 5.", "icon": "star", "xp_bonus": 100},
    {"code": "KNOWLEDGE_GUARDIAN", "name": "Knowledge Guardian",
     "description": "Completed a full adventure from start to final challenge.", "icon": "shield",
     "xp_bonus": 250},
    {"code": "CYBER_DEFENDER", "name": "Cyber Defender",
     "description": "Mastered the Cybersecurity adventure.", "icon": "lock", "xp_bonus": 150},
]


def seed_achievements(db: Session) -> None:
    for entry in ACHIEVEMENT_CATALOG:
        existing = db.query(Achievement).filter(Achievement.code == entry["code"]).first()
        if not existing:
            db.add(Achievement(**entry))
    db.commit()


def _award(db: Session, user: User, code: str) -> bool:
    """Award an achievement to a user if not already earned. Returns True if newly awarded."""
    achievement = db.query(Achievement).filter(Achievement.code == code).first()
    if not achievement:
        return False
    already = db.query(UserAchievement).filter(
        UserAchievement.user_id == user.id, UserAchievement.achievement_code == code
    ).first()
    if already:
        return False
    db.add(UserAchievement(user_id=user.id, achievement_id=achievement.id, achievement_code=code))
    user.total_xp += achievement.xp_bonus
    # Achievement bonus XP can itself cross a level threshold -- recompute immediately.
    user.player_level = calculate_level(user.total_xp).level
    db.commit()
    return True


def check_and_award_achievements(db: Session, user: User, game_topic: str = "") -> List[str]:
    """
    Evaluate all achievement conditions for a user and award any newly earned ones.
    Returns the list of achievement codes newly awarded.
    """
    newly_awarded: List[str] = []

    total_games = db.query(Progress).filter(Progress.user_id == user.id).count()
    if total_games >= 1:
        if _award(db, user, "FIRST_ADVENTURE"):
            newly_awarded.append("FIRST_ADVENTURE")
    if total_games >= 3:
        if _award(db, user, "GAME_EXPLORER"):
            newly_awarded.append("GAME_EXPLORER")

    correct_attempts = db.query(QuestionAttempt).filter(
        QuestionAttempt.user_id == user.id, QuestionAttempt.is_correct == True  # noqa: E712
    ).count()
    if correct_attempts >= 1:
        if _award(db, user, "FIRST_CORRECT_ANSWER"):
            newly_awarded.append("FIRST_CORRECT_ANSWER")
    if correct_attempts >= 25:
        if _award(db, user, "QUIZ_MASTER"):
            newly_awarded.append("QUIZ_MASTER")

    # Streak: last 3 attempts (by created_at) all correct
    recent = db.query(QuestionAttempt).filter(
        QuestionAttempt.user_id == user.id
    ).order_by(QuestionAttempt.created_at.desc()).limit(3).all()
    if len(recent) == 3 and all(a.is_correct for a in recent):
        if _award(db, user, "STREAK_STARTER"):
            newly_awarded.append("STREAK_STARTER")

    if user.mastery_score >= 100:
        if _award(db, user, "TOPIC_MASTER"):
            newly_awarded.append("TOPIC_MASTER")

    if user.player_level >= 5:
        if _award(db, user, "LEVEL_UP"):
            newly_awarded.append("LEVEL_UP")

    completed_games = db.query(Progress).filter(
        Progress.user_id == user.id, Progress.is_completed == True  # noqa: E712
    ).count()
    if completed_games >= 1:
        if _award(db, user, "KNOWLEDGE_GUARDIAN"):
            newly_awarded.append("KNOWLEDGE_GUARDIAN")

    if game_topic and "cyber" in game_topic.lower() and completed_games >= 1:
        if _award(db, user, "CYBER_DEFENDER"):
            newly_awarded.append("CYBER_DEFENDER")

    return newly_awarded
