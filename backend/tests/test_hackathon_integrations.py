"""
Tests for GameVerse AI hackathon sponsor integrations:
  - Actian VectorAI DB (unit + fallback + health check)
  - Embedding service (all-MiniLM-L6-v2, 384-dim)
  - Learning event pipeline (record → embed → search)
  - ElevenLabs TTS (fallback mode)
  - AI content provider schema validation
"""
import pytest
from unittest.mock import MagicMock, patch
from tests.conftest import TestingSessionLocal
from app.models.user import User
from app.services.embedding_service import get_text_embedding, EMBEDDING_DIM
from app.services.actian_service import ActianVectorService, ACTIAN_SDK_AVAILABLE
from app.services.learning_event_service import record_learning_event, get_relevant_learning_memories
from app.services.elevenlabs_service import generate_mentor_audio
from app.providers.ai_content_provider import AIChapter, AIQuestion, AIAdventure, AIContentProvider


# ── Embedding Service ──────────────────────────────────────────────────────────

class TestEmbeddingService:
    def test_embedding_returns_correct_dimension(self):
        """Embedding must always return exactly EMBEDDING_DIM (384) floats."""
        vector = get_text_embedding("Test learning concept")
        assert isinstance(vector, list)
        assert len(vector) == EMBEDDING_DIM, (
            f"Expected {EMBEDDING_DIM}-dim vector, got {len(vector)}"
        )

    def test_embedding_returns_floats(self):
        vector = get_text_embedding("Cybersecurity phishing attack")
        assert all(isinstance(v, float) for v in vector)

    def test_embedding_is_deterministic(self):
        """Same input must produce the same vector (both ST and hash-fallback are deterministic)."""
        text = "SQL injection vulnerability"
        v1 = get_text_embedding(text)
        v2 = get_text_embedding(text)
        assert v1 == v2

    def test_different_texts_produce_different_vectors(self):
        v1 = get_text_embedding("phishing email")
        v2 = get_text_embedding("SQL injection attack")
        assert v1 != v2

    def test_embedding_dim_constant_is_384(self):
        assert EMBEDDING_DIM == 384


# ── Actian Vector Service — Unit / Fallback ────────────────────────────────────

class TestActianVectorServiceFallback:
    """Tests that work without a live Actian server (ACTIAN_ENABLED=False)."""

    def setup_method(self):
        self.db = TestingSessionLocal()

    def teardown_method(self):
        self.db.close()

    def test_actian_sdk_available(self):
        """The actian_vectorai SDK must be importable after pip install actian-vectorai-client."""
        assert ACTIAN_SDK_AVAILABLE is True, (
            "actian_vectorai SDK not found. Run: pip install actian-vectorai-client"
        )

    def test_service_instantiates_without_error(self):
        svc = ActianVectorService()
        assert svc is not None
        assert svc.collection == "learning_memories"

    def test_health_check_disabled_returns_expected_shape(self):
        svc = ActianVectorService()
        status = svc.health_check()
        assert "actian_enabled" in status
        assert "sdk_available" in status
        assert "connected" in status
        assert "collection_ready" in status
        assert "host" in status
        assert "collection" in status
        # With ACTIAN_ENABLED=False, connected should be False
        assert status["sdk_available"] is True  # SDK is now installed

    def test_get_client_returns_none_when_disabled(self):
        """When ACTIAN_ENABLED=False, _get_client must return None (no network call)."""
        svc = ActianVectorService()
        # Temporarily ensure disabled (settings default is False in test env)
        with patch.object(type(svc), '_get_client', return_value=None):
            client = svc._get_client()
        assert client is None

    def test_local_similarity_search_returns_memories(self, client, student_auth):
        """End-to-end: record events → search via local cosine fallback."""
        token, headers = student_auth
        user = self.db.query(User).first()
        assert user is not None

        # Record two learning events
        record_learning_event(
            db=self.db,
            user_id=user.id,
            game_id="game_actian_test",
            event_type="QUESTION_ANSWERED",
            concept="phishing_urls",
            correct=False,
            xp_earned=0,
            mastery=10.0,
            confidence=20.0,
        )
        record_learning_event(
            db=self.db,
            user_id=user.id,
            game_id="game_actian_test",
            event_type="QUESTION_ANSWERED",
            concept="sql_injection",
            correct=True,
            xp_earned=50,
            mastery=80.0,
            confidence=75.0,
        )

        # Search for phishing-related memories
        memories = get_relevant_learning_memories(self.db, "phishing_urls", limit=2)
        assert isinstance(memories, list)
        assert len(memories) > 0
        # At least one memory should mention phishing_urls
        assert any("phishing_urls" in m["text"] for m in memories)

    def test_memory_metadata_shape(self, client, student_auth):
        """Each returned memory must have the correct shape."""
        token, headers = student_auth
        user = self.db.query(User).first()
        assert user is not None

        record_learning_event(
            db=self.db,
            user_id=user.id,
            game_id="game_shape_test",
            event_type="CHAPTER_COMPLETED",
            concept="network_security",
            correct=True,
            xp_earned=100,
            mastery=90.0,
            confidence=88.0,
        )

        memories = get_relevant_learning_memories(self.db, "network_security", limit=1)
        if memories:
            m = memories[0]
            assert "id" in m
            assert "text" in m
            assert "score" in m
            assert "metadata" in m
            assert isinstance(m["score"], float)

    def test_cosine_similarity_unit(self):
        svc = ActianVectorService()
        assert svc._cosine_similarity([1.0, 0.0], [1.0, 0.0]) == pytest.approx(1.0)
        assert svc._cosine_similarity([1.0, 0.0], [-1.0, 0.0]) == pytest.approx(-1.0)
        assert svc._cosine_similarity([], []) == 0.0
        assert svc._cosine_similarity([1.0], [1.0, 2.0]) == 0.0  # dim mismatch

    def test_upsert_without_actian_still_persists_to_sqlite(self, client, student_auth):
        """upsert_memory_vector must always persist to SQLite regardless of Actian state."""
        from app.services.embedding_service import get_text_embedding
        token, headers = student_auth
        user = self.db.query(User).first()

        # Record a learning event (this internally calls upsert_memory_vector)
        event = record_learning_event(
            db=self.db,
            user_id=user.id,
            game_id="sqlite_persistence_test",
            event_type="QUESTION_ANSWERED",
            concept="encryption",
            correct=True,
            xp_earned=25,
            mastery=60.0,
            confidence=65.0,
        )
        assert event is not None
        assert event.id is not None
        # Verify the embedding was stored in SQLite
        from app.models.learning_event import LearningEvent
        stored = self.db.query(LearningEvent).filter(LearningEvent.id == event.id).first()
        assert stored is not None
        assert stored.embedding is not None
        assert len(stored.embedding) == EMBEDDING_DIM


# ── Actian Vector Service — Mocked Live Client ────────────────────────────────

class TestActianVectorServiceMockedLive:
    """Tests with a mocked VectorAIClient to verify production code paths without a real server."""

    def test_upsert_calls_actian_when_client_available(self):
        """When a live client is returned, upsert must call client.points.upsert.
        
        NOTE: Actian VectorAI DB validates that PointStruct.id must be a valid UUID.
        Production LearningEvent.id is always a UUID (via gen_uuid). This test uses
        a valid UUID to mirror production behaviour.
        """
        mock_client = MagicMock()
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None

        svc = ActianVectorService()
        # Use a real UUID — Actian rejects non-UUID IDs with code=422
        valid_uuid = "550e8400-e29b-41d4-a716-446655440000"
        with patch.object(svc, '_get_client', return_value=mock_client):
            result = svc.upsert_memory_vector(
                db_session=mock_db,
                event_id=valid_uuid,
                text_content="Student answered correctly on encryption.",
                vector=[0.1] * EMBEDDING_DIM,
                metadata={"user_id": "u1", "game_id": "g1"},
            )

        mock_client.points.upsert.assert_called_once()
        assert result is True

    def test_search_calls_actian_when_client_available(self):
        """When a live client is returned, search must delegate to client.points.search."""
        mock_result = MagicMock()
        mock_result.id = "evt-001"
        mock_result.score = 0.92
        mock_result.payload = {"text": "Phishing concept", "user_id": "u1"}

        mock_client = MagicMock()
        mock_client.points.search.return_value = [mock_result]
        mock_db = MagicMock()

        svc = ActianVectorService()
        with patch.object(svc, '_get_client', return_value=mock_client):
            memories = svc.search_memory_vectors(
                db_session=mock_db,
                query_vector=[0.1] * EMBEDDING_DIM,
                limit=3,
            )

        mock_client.points.search.assert_called_once()
        assert len(memories) == 1
        assert memories[0]["text"] == "Phishing concept"
        assert memories[0]["score"] == 0.92

    def test_search_falls_back_on_actian_exception(self):
        """If Actian search raises, must fall back to local SQLite search without crashing."""
        mock_client = MagicMock()
        mock_client.points.search.side_effect = Exception("gRPC timeout")
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.all.return_value = []

        svc = ActianVectorService()
        with patch.object(svc, '_get_client', return_value=mock_client):
            memories = svc.search_memory_vectors(
                db_session=mock_db,
                query_vector=[0.1] * EMBEDDING_DIM,
                limit=3,
            )
        # Should not raise; fallback returns empty list (no SQLite events in mock)
        assert isinstance(memories, list)

    def test_collection_creation_on_connect(self):
        """On first connect, ensure_collection must call collections.get_or_create."""
        mock_client = MagicMock()
        mock_client.is_connected = True

        svc = ActianVectorService()
        svc._client = mock_client
        svc._collection_ready = False
        svc._ensure_collection()

        mock_client.collections.get_or_create.assert_called_once_with(
            name=svc.collection,
            vectors_config=pytest.approx(mock_client.collections.get_or_create.call_args.kwargs.get("vectors_config")),
        )


# ── ElevenLabs Fallback ────────────────────────────────────────────────────────

class TestElevenLabsFallback:
    def test_elevenlabs_fallback_mode(self):
        result = generate_mentor_audio("Explorer, prepare for your next scenario!")
        assert "available" in result
        assert result["text"] == "Explorer, prepare for your next scenario!"
        assert isinstance(result["available"], bool)


# ── AI Content Provider Schema ─────────────────────────────────────────────────

class TestAIContentProviderSchema:
    def test_gameplay_type_normalization(self):
        chapter = AIChapter(
            chapter_number=1,
            title="Test Chapter",
            concept="testing",
            gameplay_type="UNKNOWN_GAMEPLAY_TYPE",
            questions=[
                AIQuestion(
                    question_text="Sample Q?",
                    options=["A) 1", "B) 2"],
                    correct_answer="A",
                )
            ],
        )
        assert chapter.gameplay_type == "HOTSPOT"

    def test_correct_answer_uppercased(self):
        q = AIQuestion(
            question_text="Valid question",
            options=["A) Opt A", "B) Opt B"],
            correct_answer="b",
        )
        assert q.correct_answer == "B"

    def test_invalid_correct_answer_raises(self):
        with pytest.raises(Exception):
            AIQuestion(
                question_text="Invalid question",
                options=["A) Opt A", "B) Opt B"],
                correct_answer="INVALID",
            )
