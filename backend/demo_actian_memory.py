#!/usr/bin/env python3
"""
GameVerse AI — Actian VectorAI DB Semantic Memory Demonstration Utility
======================================================================
This script demonstrates the complete load-bearing semantic memory flow:
1. Ingestion: Ingest realistic learning events into SQLite and Actian VectorAI DB.
2. Embedding: Generate 384-dimensional embeddings via sentence-transformers (all-MiniLM-L6-v2).
3. Retrieval: Execute semantic search queries over the "learning_memories" collection.
4. Adaptation: Generate personalized learning recommendations and insights.

Works with live Actian VectorAI DB if running/configured, otherwise falls back gracefully
to local SQLite cosine similarity search.
"""
import os
import sys
import logging

# Ensure backend dir is on path
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

from app.core.database import init_db, SessionLocal
from app.models.user import User, UserRole
from app.models.learning_event import LearningEvent
from app.services.learning_event_service import record_learning_event, get_relevant_learning_memories
from app.services.actian_service import actian_vector_service


def run_demo():
    print("=" * 70)
    print("   GAMEVERSE AI — ACTIAN VECTORAI DB SEMANTIC MEMORY DEMO")
    print("=" * 70)

    # 1. Health check & setup
    print("\n--- [Step 1] Checking Vector Database Status ---")
    status = actian_vector_service.health_check()
    
    is_actian_active = status.get("connected", False) and status.get("actian_enabled", False)
    if is_actian_active:
        print(f"Actian status: \033[92mONLINE (Host: {status['host']})\033[0m")
        print(f"Collection: '{status['collection']}' (Ready: {status['collection_ready']})")
    else:
        print("Actian status: \033[93mOFFLINE / DISABLED (Using local SQLite fallback)\033[0m")
        print(f"Detail: Actian Enabled: {status['actian_enabled']}, SDK Available: {status['sdk_available']}, Connected: {status['connected']}")

    # Initialize SQLite database schema
    init_db()
    db = SessionLocal()

    try:
        # Create a clean demo user if they don't exist
        demo_email = "demo_student@gameverse.ai"
        user = db.query(User).filter(User.email == demo_email).first()
        if not user:
            print("\nCreating demo student account...")
            user = User(
                name="Alex LoopExplorer",
                email=demo_email,
                password_hash="demo_password_hash",
                role=UserRole.STUDENT,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        else:
            print(f"\nFound existing demo student: {user.name} ({user.id})")

        # Clean up old demo memories to keep the demo clean and deterministic
        deleted = db.query(LearningEvent).filter(LearningEvent.user_id == user.id).delete()
        if deleted > 0:
            print(f"Cleared {deleted} prior demo learning memories from SQLite.")
            db.commit()

        # 2. Generate and record realistic learning memories
        print("\n--- [Step 2] Ingesting 5 Realistic Learning Events ---")
        
        events_data = [
            {
                "concept": "Python loops / repeated execution",
                "correct": False,
                "event_type": "QUESTION_ANSWERED",
                "attempts": 4,
                "xp_earned": 0,
                "mastery": 15.0,
                "confidence": 25.0,
                "gameplay_type": "HOTSPOT"
            },
            {
                "concept": "cybersecurity concepts",
                "correct": True,
                "event_type": "CHAPTER_COMPLETED",
                "attempts": 1,
                "xp_earned": 100,
                "mastery": 95.0,
                "confidence": 90.0,
                "gameplay_type": "SCENARIO"
            },
            {
                "concept": "supervised vs unsupervised machine learning",
                "correct": False,
                "event_type": "QUESTION_ANSWERED",
                "attempts": 3,
                "xp_earned": 10,
                "mastery": 40.0,
                "confidence": 35.0,
                "gameplay_type": "MCQ"
            },
            {
                "concept": "practicing Python for-loops",
                "correct": True,
                "event_type": "QUESTION_ANSWERED",
                "attempts": 1,
                "xp_earned": 50,
                "mastery": 80.0,
                "confidence": 85.0,
                "gameplay_type": "HOTSPOT"
            },
            {
                "concept": "nested iteration",
                "correct": False,
                "event_type": "QUESTION_ANSWERED",
                "attempts": 3,
                "xp_earned": 0,
                "mastery": 30.0,
                "confidence": 40.0,
                "gameplay_type": "HOTSPOT"
            }
        ]

        recorded_events = []
        for i, data in enumerate(events_data, 1):
            event = record_learning_event(
                db=db,
                user_id=user.id,
                game_id="demo-game-123",
                event_type=data["event_type"],
                correct=data["correct"],
                attempts=data["attempts"],
                xp_earned=data["xp_earned"],
                mastery=data["mastery"],
                confidence=data["confidence"],
                concept=data["concept"],
                gameplay_type=data["gameplay_type"]
            )
            recorded_events.append(event)
            print(f"  [{i}] Ingested Event: '{data['concept']}' -> Correct: {data['correct']}")
            print(f"      Text Memory: \"{event.text_content}\"")
        
        # 3. Perform semantic similarity search
        query = "I'm having trouble understanding repeated execution in Python"
        print(f"\n--- [Step 3] Querying Semantic Vector Store ---")
        print(f"Query: \"{query}\"")
        
        memories = get_relevant_learning_memories(db, query, limit=3)
        print(f"Retrieved {len(memories)} matching memories:")

        for idx, m in enumerate(memories, 1):
            print(f"\n  Rank {idx} | Similarity Score: {m['score']:.4f}")
            print(f"  Memory text: \"{m['text']}\"")
            meta = m.get("metadata", {})
            print(f"  Metadata: concept='{meta.get('concept')}' | correct={meta.get('correct')} | type={meta.get('event_type')}")

        # 4. Personalized Insights & Adaptive Learning Recommendations
        print(f"\n--- [Step 4] Personalized Adaptive Recommendation ---")
        
        struggled_concepts = []
        improved_concepts = []
        for m in memories:
            meta = m.get("metadata", {})
            concept = meta.get("concept", "")
            correct = meta.get("correct", False)
            if not correct:
                struggled_concepts.append(concept)
            else:
                improved_concepts.append(concept)

        print("\033[1mPersonalized Insights:\033[0m")
        if struggled_concepts:
            print(f"  - The learner is currently struggling with: \033[91m{', '.join(struggled_concepts)}\033[0m")
        if improved_concepts:
            print(f"  - The learner has successfully grasped: \033[92m{', '.join(improved_concepts)}\033[0m")

        print("\n\033[1mPersonalized Adaptive Path Recommendation:\033[0m")
        if any("loop" in c.lower() or "iteration" in c.lower() or "repeat" in c.lower() for c in struggled_concepts):
            print("  \033[94m-> ACTIONABLE DECISION:\033[0m The student struggles with loop concepts (repeated execution, nested iteration)")
            print("     but has successfully practiced basic 'for-loops'. Recommend adapting the next gameplay chapter")
            print("     to serve a simplified visual code-tracing scenario on nested loop structures. Temporarily halt")
            print("     advancing to more complex programming concepts until loop mastery reaches >70%.")
        else:
            print("  \033[94m-> ACTIONABLE DECISION:\033[0m Continue on the default path, building towards advanced objectives.")

        # 5. Semantic vs Keyword explanation
        print(f"\n--- [Step 5] Demonstrating Semantic Search (No Keyword Matching) ---")
        
        # Examine the retrieved memories for keyword overlaps
        for idx, m in enumerate(memories, 1):
            m_text = m['text']
            concept = m.get("metadata", {}).get("concept", "")
            
            # Count word matches between query and concept
            query_words = set(w.lower() for w in query.replace("/", " ").split() if len(w) > 3)
            concept_words = set(w.lower() for w in concept.replace("/", " ").split() if len(w) > 3)
            overlap = query_words.intersection(concept_words)
            
            print(f"  Rank {idx} concept: '{concept}'")
            print(f"    - Query terms: {list(query_words)}")
            print(f"    - Concept terms: {list(concept_words)}")
            if overlap:
                print(f"    - Keyword matches: {list(overlap)} (Matches found)")
            else:
                print(f"    - \033[92mKeyword matches: None (100% SEMANTIC MATCH via all-MiniLM-L6-v2 vector retrieval!)\033[0m")

        print("\nDemo finished successfully.")
        print("=" * 70)

    finally:
        db.close()


if __name__ == "__main__":
    run_demo()
