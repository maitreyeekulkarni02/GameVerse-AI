import logging
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from app.models.learning_event import LearningEvent
from app.services.embedding_service import get_text_embedding
from app.services.actian_service import actian_vector_service

logger = logging.getLogger(__name__)

def record_learning_event(
    db: Session,
    user_id: str,
    game_id: str,
    event_type: str,
    chapter_id: Optional[str] = None,
    question_id: Optional[str] = None,
    correct: Optional[bool] = None,
    attempts: Optional[int] = None,
    xp_earned: Optional[int] = None,
    mastery: Optional[float] = None,
    confidence: Optional[float] = None,
    concept: Optional[str] = None,
    gameplay_type: Optional[str] = None,
) -> LearningEvent:
    """
    Creates a LearningEvent record in SQLite and indexes its vector representation in Actian Vector DB.
    """
    event = LearningEvent(
        user_id=user_id,
        game_id=game_id,
        chapter_id=chapter_id,
        event_type=event_type,
        question_id=question_id,
        correct=correct,
        attempts=attempts,
        xp_earned=xp_earned,
        mastery=mastery,
        confidence=confidence,
        concept=concept,
        gameplay_type=gameplay_type,
    )
    db.add(event)
    db.commit()
    db.refresh(event)

    # Build semantic memory string
    status_str = "correctly" if correct is True else ("incorrectly" if correct is False else "engaged")
    concept_str = f"concept '{concept}'" if concept else "general concepts"
    gameplay_str = f"using {gameplay_type} gameplay" if gameplay_type else ""
    
    text_memory = (
        f"Learning Event [{event_type}]: Student answered {status_str} on {concept_str} {gameplay_str}. "
        f"XP Earned: {xp_earned or 0}. Mastery: {mastery or 0.0}%. Confidence: {confidence or 0.0}%."
    )

    try:
        # Generate 384-dimension vector (all-MiniLM-L6-v2 via sentence-transformers)
        vector = get_text_embedding(text_memory)
        metadata = {
            "user_id": user_id,
            "game_id": game_id,
            "chapter_id": chapter_id or "",
            "event_type": event_type,
            "concept": concept or "",
            "correct": correct if correct is not None else False,
        }
        # Index memory vector into Actian Vector DB & SQLite
        actian_vector_service.upsert_memory_vector(
            db_session=db,
            event_id=event.id,
            text_content=text_memory,
            vector=vector,
            metadata=metadata
        )
    except Exception as exc:
        logger.error("Failed to index learning event in vector store: %s", exc, exc_info=True)

    return event

def get_relevant_learning_memories(
    db: Session,
    topic: str,
    limit: int = 3
) -> List[Dict[str, Any]]:
    """
    Queries Actian Vector DB for top-k previous learning memories semantically relevant to the topic.
    """
    try:
        query_text = f"Learning experiences, mistakes, and performance on {topic}"
        query_vector = get_text_embedding(query_text)
        return actian_vector_service.search_memory_vectors(db, query_vector, limit=limit, query_text=topic)
    except Exception as exc:
        logger.error("Failed to retrieve learning memories: %s", exc, exc_info=True)
        return []
