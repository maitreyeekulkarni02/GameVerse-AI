import pytest
from unittest.mock import MagicMock, patch
from tests.conftest import TestingSessionLocal
from app.models.user import User, UserRole
from app.models.learning_event import LearningEvent
from app.services.embedding_service import get_text_embedding, EMBEDDING_DIM
from app.services.actian_service import ActianVectorService
from app.services.learning_event_service import record_learning_event, get_relevant_learning_memories


class TestActianMemorySemanticSuite:
    def setup_method(self):
        self.db = TestingSessionLocal()
        # Clean up any existing demo user to isolate each test
        self.demo_email = "test_memory_suite@gameverse.ai"
        user = self.db.query(User).filter(User.email == self.demo_email).first()
        if user:
            self.db.query(LearningEvent).filter(LearningEvent.user_id == user.id).delete()
            self.db.delete(user)
            self.db.commit()

        # Create fresh test user
        self.user = User(
            name="Test Explorer",
            email=self.demo_email,
            password_hash="test_pwd",
            role=UserRole.STUDENT
        )
        self.db.add(self.user)
        self.db.commit()
        self.db.refresh(self.user)

    def teardown_method(self):
        # Clean up events and user
        if hasattr(self, "user") and self.user.id:
            self.db.query(LearningEvent).filter(LearningEvent.user_id == self.user.id).delete()
            self.db.delete(self.user)
            self.db.commit()
        self.db.close()

    def test_embedding_returns_384_dimensions(self):
        """Verify that get_text_embedding returns exactly 384 dimensions matching all-MiniLM-L6-v2."""
        vector = get_text_embedding("Student struggles with Python loops / repeated execution.")
        assert isinstance(vector, list)
        assert len(vector) == 384
        assert all(isinstance(v, float) for v in vector)
        assert EMBEDDING_DIM == 384

    def test_memory_payload_structure(self):
        """Verify the exact dictionary structure returned by search_memory_vectors."""
        # Insert a memory
        record_learning_event(
            db=self.db,
            user_id=self.user.id,
            game_id="g1",
            event_type="QUESTION_ANSWERED",
            correct=False,
            concept="Python loops / repeated execution",
        )

        memories = get_relevant_learning_memories(self.db, "repeated execution", limit=1)
        assert len(memories) == 1
        m = memories[0]
        assert "id" in m
        assert "text" in m
        assert "score" in m
        assert "metadata" in m
        assert isinstance(m["id"], str)
        assert isinstance(m["text"], str)
        assert isinstance(m["score"], float)
        assert isinstance(m["metadata"], dict)
        
        # Verify metadata keys
        meta = m["metadata"]
        assert meta["user_id"] == self.user.id
        assert meta["game_id"] == "g1"
        assert meta["concept"] == "Python loops / repeated execution"
        assert meta["correct"] is False

    def test_semantic_query_generation(self):
        """Verify that get_relevant_learning_memories correctly generates query vectors."""
        with patch("app.services.learning_event_service.get_text_embedding") as mock_embed:
            mock_embed.return_value = [0.1] * EMBEDDING_DIM
            get_relevant_learning_memories(self.db, "cybersecurity concepts", limit=2)
            
            # The service appends context to the query
            expected_query = "Learning experiences, mistakes, and performance on cybersecurity concepts"
            mock_embed.assert_called_with(expected_query)

    def test_top_k_result_handling(self):
        """Verify that top-k limits are respected correctly (returns <= limit)."""
        # Insert 5 memories
        concepts = ["loops", "cybersecurity", "machine learning", "for-loops", "nested iteration"]
        for c in concepts:
            record_learning_event(
                db=self.db,
                user_id=self.user.id,
                game_id="g1",
                event_type="QUESTION_ANSWERED",
                correct=True,
                concept=c,
            )

        # Retrieve with limit=3
        memories = get_relevant_learning_memories(self.db, "Python loops", limit=3)
        assert len(memories) == 3

        # Retrieve with limit=1
        memories_1 = get_relevant_learning_memories(self.db, "Python loops", limit=1)
        assert len(memories_1) == 1

    def test_actian_search_path_mocked(self):
        """Verify the Actian VectorAI DB search path is followed when client is active."""
        mock_client = MagicMock()
        mock_result = MagicMock()
        mock_result.id = "test-event-uuid"
        mock_result.score = 0.99
        mock_result.payload = {
            "text": "Learning Event: Student struggled with loops",
            "user_id": "test-user-id",
            "concept": "loops"
        }
        mock_client.points.search.return_value = [mock_result]

        svc = ActianVectorService()
        with patch.object(svc, '_get_client', return_value=mock_client):
            memories = svc.search_memory_vectors(
                db_session=self.db,
                query_vector=[0.1] * EMBEDDING_DIM,
                limit=1,
            )
            
            mock_client.points.search.assert_called_once()
            assert len(memories) == 1
            assert memories[0]["id"] == "test-event-uuid"
            assert memories[0]["score"] == 0.99
            assert memories[0]["text"] == "Learning Event: Student struggled with loops"

    def test_fallback_search_path(self):
        """Verify search gracefully falls back to local SQLite cosine similarity when Actian is offline."""
        # Record a memory
        record_learning_event(
            db=self.db,
            user_id=self.user.id,
            game_id="g1",
            event_type="QUESTION_ANSWERED",
            correct=True,
            concept="cybersecurity concepts",
        )

        svc = ActianVectorService()
        # Mock _get_client to return None (i.e. Actian offline/disabled)
        with patch.object(svc, '_get_client', return_value=None):
            with patch.object(svc, '_local_similarity_search') as mock_fallback:
                mock_fallback.return_value = [{"id": "fallback-id", "score": 0.85}]
                
                res = svc.search_memory_vectors(
                    db_session=self.db,
                    query_vector=[0.1] * EMBEDDING_DIM,
                    limit=2,
                    query_text="cybersecurity"
                )
                mock_fallback.assert_called_once()
                assert len(res) == 1
                assert res[0]["id"] == "fallback-id"

    def test_deterministic_test_data_rankings(self):
        """Verify rankings are semantic and correct based on the 5 realistic learning memories."""
        events_data = [
            {"concept": "Python loops / repeated execution", "correct": False},
            {"concept": "cybersecurity concepts", "correct": True},
            {"concept": "supervised vs unsupervised machine learning", "correct": False},
            {"concept": "practicing Python for-loops", "correct": True},
            {"concept": "nested iteration", "correct": False}
        ]

        for data in events_data:
            record_learning_event(
                db=self.db,
                user_id=self.user.id,
                game_id="g1",
                event_type="QUESTION_ANSWERED",
                correct=data["correct"],
                concept=data["concept"],
            )

        # Query specifically for loop concepts
        query_text = "I'm having trouble understanding repeated execution in Python"
        memories = get_relevant_learning_memories(self.db, query_text, limit=3)

        assert len(memories) == 3
        concepts = [m["metadata"]["concept"] for m in memories]
        
        # Verify the retrieved concepts are relevant to loops/iteration rather than ML or cybersecurity
        assert "Python loops / repeated execution" in concepts
        assert "practicing Python for-loops" in concepts or "nested iteration" in concepts
        
        # Unrelated topics like machine learning or cybersecurity should not be in the top 2 matches
        assert "cybersecurity concepts" not in concepts[:2]
        assert "supervised vs unsupervised machine learning" not in concepts[:2]
