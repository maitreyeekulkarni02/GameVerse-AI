"""
Seed the database with demo data so the frontend (and reviewers) can
immediately explore GameVerse AI without manual setup:

    - 5 demo users (one per role)
    - 5 demo educational games (auto-generated via the same pipeline
      real users would use)
    - 1 corporate scenario (Banking Fraud Detection)
    - sample leaderboard activity (varied XP)
    - achievement catalog
    - sample doubts (one open, one answered)
    - sample verification record (one game pre-verified)
"""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from app.core.database import SessionLocal, init_db
from app.models.user import User, UserRole
from app.models.doubt import Doubt, DoubtStatus
from app.core.security import hash_password
from app.services import achievement_service, corporate_service, game_generation_service
from app.services.verification_service import apply_verification_decision
from app.schemas.verification import VerificationRequest
from datetime import datetime, timezone

DEMO_PASSWORD = "GameVerse@2026"

DEMO_USERS = [
    {"name": "Ava Student", "email": "student@gameverse.demo", "role": UserRole.STUDENT},
    {"name": "Dr. Aarav Mehta", "email": "teacher@gameverse.demo", "role": UserRole.TEACHER},
    {"name": "Prof. Ananya Rao", "email": "trainer@gameverse.demo", "role": UserRole.TRAINER},
    {"name": "Alex Morgan", "email": "employee@gameverse.demo", "role": UserRole.CORPORATE_EMPLOYEE},
    {"name": "System Admin", "email": "admin@gameverse.demo", "role": UserRole.ADMIN},
]

DEMO_GAME_PROMPTS = [
    ("Teach me Photosynthesis", "beginner"),
    ("Teach me Machine Learning", "beginner"),
    ("Teach me Cybersecurity", "beginner"),
    ("Teach me Data Structures", "beginner"),
    ("Teach me Probability", "beginner"),
]


def seed():
    init_db()
    db = SessionLocal()
    try:
        print("Seeding achievements...")
        achievement_service.seed_achievements(db)

        print("Seeding demo users...")
        users_by_email = {}
        for entry in DEMO_USERS:
            existing = db.query(User).filter(User.email == entry["email"]).first()
            if existing:
                users_by_email[entry["email"]] = existing
                continue
            user = User(
                name=entry["name"],
                email=entry["email"],
                password_hash=hash_password(DEMO_PASSWORD),
                role=entry["role"],
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            users_by_email[entry["email"]] = user
            print(f"  created {entry['email']} ({entry['role'].value})")

        student = users_by_email["student@gameverse.demo"]
        teacher = users_by_email["teacher@gameverse.demo"]
        trainer = users_by_email["trainer@gameverse.demo"]
        employee = users_by_email["employee@gameverse.demo"]

        # Give some varied XP to non-student demo users so the leaderboard has spread
        if teacher.total_xp == 0:
            teacher.total_xp = 1200
        if trainer.total_xp == 0:
            trainer.total_xp = 2600
        db.commit()

        print("Seeding demo educational games...")
        from app.models.game import Game
        created_games = []
        for prompt, difficulty in DEMO_GAME_PROMPTS:
            existing_game = db.query(Game).filter(
                Game.creator_id == student.id, Game.prompt == prompt
            ).first()
            if existing_game:
                created_games.append(existing_game)
                continue
            game = game_generation_service.generate_game(db, student, prompt, difficulty, "education")
            created_games.append(game)
            print(f"  generated '{game.title}' ({game.topic})")

        # Pre-verify the first game so the demo has an immediately-visible
        # "VERIFIED LEARNING EXPERIENCE"
        if created_games:
            first_game = created_games[0]
            if first_game.verification_status.value != "VERIFIED":
                apply_verification_decision(
                    db, first_game, teacher,
                    VerificationRequest(decision="verify", feedback="Excellent adventure structure and pacing.",
                                         compatibility_score=95),
                )
                print(f"  verified '{first_game.title}'")

        print("Seeding corporate scenario (Banking Fraud Detection)...")
        scenario = corporate_service.seed_corporate_demo(db)
        if scenario.trainer_id is None:
            corporate_service.verify_scenario(db, scenario, trainer, "verify", "Well-structured scenario, approved.")
            print(f"  verified corporate scenario '{scenario.title}'")

        print("Seeding sample doubts...")
        existing_doubts = db.query(Doubt).filter(Doubt.student_id == student.id).count()
        if existing_doubts == 0 and created_games:
            game = created_games[1] if len(created_games) > 1 else created_games[0]
            chapter = game.chapters[0] if game.chapters else None
            open_doubt = Doubt(
                student_id=student.id,
                game_id=game.id,
                chapter_id=chapter.id if chapter else None,
                message="I don't fully understand why the model needs 'features' -- "
                        "isn't the raw data enough?",
                status=DoubtStatus.OPEN,
            )
            answered_doubt = Doubt(
                student_id=student.id,
                game_id=created_games[0].id,
                chapter_id=created_games[0].chapters[0].id if created_games[0].chapters else None,
                message="Why does the forest need sunlight specifically, and not just any light?",
                status=DoubtStatus.ANSWERED,
                answer="Great question! Plants use specific wavelengths of visible light "
                       "(mostly red and blue) that chlorophyll can absorb efficiently. "
                       "Sunlight happens to provide those wavelengths abundantly.",
                answered_by=teacher.id,
                answered_at=datetime.now(timezone.utc),
            )
            db.add(open_doubt)
            db.add(answered_doubt)
            db.commit()
            print("  seeded 1 open doubt and 1 answered doubt")

        print("Seed complete.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
