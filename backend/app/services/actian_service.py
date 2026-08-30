"""
Actian VectorAI DB service for GameVerse AI.

Provides semantic vector storage and retrieval using the official Actian VectorAI DB
gRPC client (actian-vectorai-client, imported as `actian_vectorai`).

Architecture:
  - If ACTIAN_ENABLED=True and the gRPC server is reachable:
    * Vectors are stored IN ACTIAN + mirrored to SQLite (dual-write for reliability).
    * Semantic search is executed against Actian (fast ANN search).
  - If ACTIAN_ENABLED=False or Actian is unreachable:
    * SQLite is the sole store.
    * Semantic search falls back to in-process cosine similarity over SQLite records.

This layer is LOAD-BEARING: when Actian is active, every LearningEvent generates a 384-dim
embedding that is indexed in Actian so Gemini can retrieve semantically relevant prior learning
history to personalise adventure generation.

Collection spec:
  name:      settings.ACTIAN_COLLECTION  (default: "learning_memories")
  dimension: 384  (all-MiniLM-L6-v2 output)
  distance:  Cosine
  gRPC port: 6574  (Actian VectorAI DB default; override via ACTIAN_HOST)
"""
import logging
import math
from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.learning_event import LearningEvent

logger = logging.getLogger(__name__)

# ── Actian SDK import ──────────────────────────────────────────────────────────
# Package:  actian-vectorai-client  (pip install actian-vectorai-client)
# Module:   actian_vectorai         (the actual importable module name)
try:
    from actian_vectorai import (
        VectorAIClient,
        PointStruct,
        Distance,
        VectorParams,
        CollectionNotFoundError,
    )
    ACTIAN_SDK_AVAILABLE = True
    logger.info("actian_vectorai SDK loaded successfully.")
except ImportError as _imp_err:
    ACTIAN_SDK_AVAILABLE = False
    logger.warning(
        "actian_vectorai SDK not installed (%s). "
        "ActianVectorService will operate in SQLite-fallback mode. "
        "Run: pip install actian-vectorai-client",
        _imp_err,
    )

# Embedding dimension — MUST match embedding_service.EMBEDDING_DIM and the Actian collection
_COLLECTION_DIM = 384


class ActianVectorService:
    """
    Manages vector storage and retrieval using Actian VectorAI DB (or SQLite fallback).
    Enables semantic learning-memory search for personalised Gemini-driven game adaptations.
    """

    def __init__(self) -> None:
        self.host: str = settings.ACTIAN_HOST  # e.g. "localhost:6574"
        self.collection: str = settings.ACTIAN_COLLECTION
        self._client: Optional[Any] = None
        self._collection_ready: bool = False

    # ── Client management ──────────────────────────────────────────────────────

    def _get_client(self) -> Optional[Any]:
        """
        Returns a connected VectorAIClient if Actian is enabled and reachable.
        Lazily initialises the connection and idempotently creates the collection.
        """
        if not settings.ACTIAN_ENABLED or not ACTIAN_SDK_AVAILABLE:
            return None

        try:
            if self._client is None:
                logger.info(
                    "Connecting to Actian VectorAI DB at %s (collection: %s, dim: %d)",
                    self.host, self.collection, _COLLECTION_DIM,
                )
                # VectorAIClient accepts the gRPC endpoint as `url` (first positional or kwarg).
                # timeout=10.0  prevents indefinite blocking if the server is unreachable.
                # max_retries=1 gives one retry on transient failures without long hangs.
                self._client = VectorAIClient(
                    url=self.host,
                    timeout=10.0,
                    max_retries=1,
                )
                self._client.connect()
                logger.info("Actian VectorAI DB connection established.")

            # Ensure the collection exists (idempotent — safe to call repeatedly)
            if not self._collection_ready:
                self._ensure_collection()

            return self._client

        except Exception as exc:
            logger.error("Failed to connect to Actian VectorAI DB: %s", exc)
            self._client = None
            self._collection_ready = False
            return None

    def _ensure_collection(self) -> None:
        """
        Idempotently creates the learning_memories collection with 384-dim Cosine vectors.
        Uses get_or_create so re-starts do not fail if the collection already exists.
        """
        if self._client is None:
            return
        try:
            self._client.collections.get_or_create(
                name=self.collection,
                vectors_config=VectorParams(
                    size=_COLLECTION_DIM,
                    distance=Distance.Cosine,
                ),
            )
            self._collection_ready = True
            logger.info(
                "Actian collection '%s' is ready (dim=%d, distance=Cosine).",
                self.collection, _COLLECTION_DIM,
            )
        except Exception as exc:
            logger.error("Failed to create/verify Actian collection '%s': %s", self.collection, exc)
            self._collection_ready = False

    # ── Public API ─────────────────────────────────────────────────────────────

    def health_check(self) -> Dict[str, Any]:
        """
        Returns a structured health status dict for use in the /health API endpoint.

        Returns:
            {
                "actian_enabled": bool,
                "sdk_available": bool,
                "connected": bool,
                "collection_ready": bool,
                "host": str,
                "collection": str,
            }
        """
        status: Dict[str, Any] = {
            "actian_enabled": settings.ACTIAN_ENABLED,
            "sdk_available": ACTIAN_SDK_AVAILABLE,
            "connected": False,
            "collection_ready": False,
            "host": self.host,
            "collection": self.collection,
        }

        if not settings.ACTIAN_ENABLED or not ACTIAN_SDK_AVAILABLE:
            return status

        try:
            client = self._get_client()
            if client is not None:
                result = client.health_check()
                status["connected"] = True
                status["collection_ready"] = self._collection_ready
                status["health_detail"] = result
        except Exception as exc:
            status["error"] = str(exc)

        return status

    def upsert_memory_vector(
        self,
        db_session: Session,
        event_id: str,
        text_content: str,
        vector: List[float],
        metadata: Dict[str, Any],
    ) -> bool:
        """
        Saves the learning-memory embedding.

        Always writes to SQLite (primary store).
        Additionally writes to Actian VectorAI DB when enabled and reachable.

        Returns True if Actian write succeeded, False if only SQLite write completed.
        """
        # 1. Persist to SQLite primary database ─────────────────────────────
        try:
            event = db_session.query(LearningEvent).filter(
                LearningEvent.id == event_id
            ).first()
            if event:
                event.embedding = vector
                event.text_content = text_content
                db_session.commit()
                logger.info("Persisted memory vector in SQLite for event: %s", event_id)
        except Exception as exc:
            logger.error("Failed to persist vector in SQLite: %s", exc)

        # 2. Upsert into Actian VectorAI DB ─────────────────────────────────
        client = self._get_client()
        if client:
            try:
                client.points.upsert(
                    collection_name=self.collection,
                    points=[
                        PointStruct(
                            id=event_id,
                            vector=vector,
                            payload={"text": text_content, **metadata},
                        )
                    ],
                )
                logger.info(
                    "Indexed learning memory in Actian VectorAI DB (event: %s).", event_id
                )
                return True
            except Exception as exc:
                logger.error(
                    "Actian upsert failed for event %s: %s. SQLite record is safe.", event_id, exc
                )

        return False

    def search_memory_vectors(
        self,
        db_session: Session,
        query_vector: List[float],
        limit: int = 3,
        query_text: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Performs semantic similarity search to retrieve relevant prior learning experiences.

        Actian path: fast ANN search via gRPC (used when ACTIAN_ENABLED=True and reachable).
        Fallback path: in-process cosine similarity over SQLite LearningEvent records.
        """
        client = self._get_client()
        if client:
            try:
                results = client.points.search(
                    collection_name=self.collection,
                    vector=query_vector,
                    limit=limit,
                )
                memories: List[Dict[str, Any]] = []
                for r in results:
                    payload = r.payload or {}
                    memories.append({
                        "id": r.id,
                        "text": payload.get("text", ""),
                        "score": getattr(r, "score", 0.0),
                        "metadata": {k: v for k, v in payload.items() if k != "text"},
                    })
                logger.info(
                    "Actian VectorAI DB search returned %d matches.", len(memories)
                )
                return memories
            except Exception as exc:
                logger.error(
                    "Actian search failed: %s. Falling back to SQLite cosine search.", exc
                )

        # Local fallback
        return self._local_similarity_search(db_session, query_vector, limit, query_text=query_text)

    # ── Local SQLite fallback ──────────────────────────────────────────────────

    def _local_similarity_search(
        self,
        db_session: Session,
        query_vector: List[float],
        limit: int,
        query_text: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """In-process cosine similarity search over SQLite LearningEvent records."""
        logger.info("Executing local cosine similarity search over SQLite learning events.")
        events = (
            db_session.query(LearningEvent)
            .filter(LearningEvent.embedding.isnot(None))
            .all()
        )
        if not events:
            return []

        scored: List[Tuple[float, LearningEvent]] = []
        for e in events:
            sim = self._cosine_similarity(query_vector, e.embedding)
            # Concept match boost (helps deterministic/mock embeddings give useful results)
            if e.concept and query_text and e.concept.lower() in query_text.lower():
                sim += 0.5
            elif e.text_content and query_text and any(
                w.lower() in e.text_content.lower()
                for w in query_text.lower().split()
                if len(w) > 3
            ):
                sim += 0.2
            scored.append((sim, e))

        scored.sort(key=lambda x: x[0], reverse=True)

        memories: List[Dict[str, Any]] = []
        for score, e in scored[:limit]:
            memories.append({
                "id": e.id,
                "text": e.text_content or "",
                "score": round(score, 4),
                "metadata": {
                    "user_id": e.user_id,
                    "game_id": e.game_id,
                    "chapter_id": e.chapter_id,
                    "event_type": e.event_type,
                    "concept": e.concept,
                    "gameplay_type": e.gameplay_type,
                    "correct": e.correct,
                    "attempts": e.attempts,
                    "xp_earned": e.xp_earned,
                },
            })
        return memories

    @staticmethod
    def _cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
        if not vec_a or not vec_b or len(vec_a) != len(vec_b):
            return 0.0
        dot = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a))
        norm_b = math.sqrt(sum(b * b for b in vec_b))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return dot / (norm_a * norm_b)


# Module-level singleton used across the application
actian_vector_service = ActianVectorService()
