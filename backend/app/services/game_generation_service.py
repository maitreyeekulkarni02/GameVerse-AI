"""
Orchestrates the full "one prompt -> complete learning adventure" pipeline:

    prompt -> content provider -> Game + Chapters + Questions -> video spec
    -> compatibility score -> persisted, ready-to-play adventure
"""
import uuid
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.chapter import Chapter, GameplayType
from app.models.game import Game, GameStatus, VerificationStatus
from app.models.question import Question
from app.models.user import User
from app.providers.demo_content_provider import DemoContentProvider
from app.providers.ai_content_provider import AIContentProvider
from app.services.video_generation_service import generate_video_for_game
from app.services import progress_service
from app.services.learning_event_service import record_learning_event

_demo_provider = DemoContentProvider()
_ai_provider = AIContentProvider()


def _get_provider():
    if settings.ai_enabled:
        return _ai_provider
    return _demo_provider


def calculate_compatibility_score(learning_objectives: List[str], chapters: List[Dict[str, Any]]) -> float:
    """
    Deterministic compatibility score (0-100) derived from:
      - learning objective coverage
      - chapter concept coverage
      - question coverage per chapter
      - topic alignment (all chapters reference a concept -> aligned)
    """
    objective_score = min(len(learning_objectives) * 6, 30)  # up to 30 pts
    chapter_score = min(len(chapters) * 6, 30)  # up to 30 pts

    total_questions = sum(len(c.get("questions", [])) for c in chapters)
    question_score = min(total_questions * 5, 25)  # up to 25 pts

    concepts_present = all(bool(c.get("concept")) for c in chapters)
    alignment_score = 15 if concepts_present else 5  # up to 15 pts

    score = objective_score + chapter_score + question_score + alignment_score
    return float(min(round(score, 2), 100.0))


def generate_game(db: Session, user: User, prompt: str, difficulty: str, domain: str) -> Game:
    from app.models.progress import Progress
    prior_progress = db.query(Progress).filter(
        Progress.user_id == user.id,
        Progress.topic.ilike(f"%{prompt}%")
    ).all()
    
    weak_concepts = []
    for p in prior_progress:
        if p.weak_concepts:
            weak_concepts.extend(p.weak_concepts)
    weak_concepts = list(set(weak_concepts))

    provider = _get_provider()
    adventure = provider.generate_adventure(prompt, difficulty, domain, weak_concepts=weak_concepts, db_session=db)

    compatibility_score = calculate_compatibility_score(
        adventure["learning_objectives"], adventure["chapters"]
    )

    game = Game(
        title=adventure["title"],
        topic=adventure["topic"],
        prompt=prompt,
        description=adventure["description"],
        domain=domain,
        world_name=adventure["world_name"],
        story_preview=adventure["story_preview"],
        opening_scene=adventure["opening_scene"],
        ending_scene=adventure["ending_scene"],
        learning_objectives=adventure["learning_objectives"],
        difficulty=difficulty,
        status=GameStatus.GENERATED,
        verification_status=VerificationStatus.PENDING,
        compatibility_score=compatibility_score,
        creator_id=user.id,
    )
    db.add(game)
    db.flush()  # get game.id without full commit

    # Attach a stable id to each final-challenge question up front
    final_challenge = adventure["final_challenge"]
    for q in final_challenge["questions"]:
        q["id"] = str(uuid.uuid4())
    game.final_challenge = final_challenge

    chapters_for_video: List[Dict[str, Any]] = []
    for idx, chapter_data in enumerate(adventure["chapters"]):
        chapter = Chapter(
            game_id=game.id,
            chapter_number=chapter_data["chapter_number"],
            title=chapter_data["title"],
            story_text=chapter_data["story_text"],
            concept=chapter_data["concept"],
            learning_objective=chapter_data["learning_objective"],
            mission=chapter_data["mission"],
            gameplay_type=GameplayType(chapter_data["gameplay_type"]),
            gameplay_config=chapter_data["gameplay_config"],
            world_event=chapter_data["world_event"],
            xp_reward=chapter_data["xp_reward"],
            difficulty=chapter_data["difficulty"],
            is_unlocked=(idx == 0),  # only chapter 1 starts unlocked
            is_completed=False,
        )
        db.add(chapter)
        db.flush()

        for q_data in chapter_data["questions"]:
            question = Question(
                chapter_id=chapter.id,
                game_id=game.id,
                question_text=q_data["question_text"],
                options=q_data["options"],
                correct_answer=q_data["correct_answer"],
                explanation=q_data["explanation"],
                hint=q_data["hint"],
                difficulty=q_data["difficulty"],
                concept=q_data["concept"],
                xp_reward=q_data["xp_reward"],
                is_final_challenge=False,
            )
            db.add(question)

        chapters_for_video.append(chapter_data)

    db.commit()
    db.refresh(game)

    # Generate the story-style explainer video BEFORE gameplay can start
    generate_video_for_game(db, game, chapters_for_video)

    # Initialize progress tracking for the creator
    progress_service.get_or_create_progress(db, user.id, game.id, game.topic)
    db.commit()

    record_learning_event(
        db=db,
        user_id=user.id,
        game_id=game.id,
        event_type="GAME_STARTED",
        concept=game.topic,
    )

    db.refresh(game)
    return game
