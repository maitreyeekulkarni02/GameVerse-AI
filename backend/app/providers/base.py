"""
Abstract base class for content providers. Any provider (demo or AI-backed)
must produce a fully structured "adventure" dict from a free-text prompt.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class BaseContentProvider(ABC):
    name: str = "base"

    @abstractmethod
    def generate_adventure(self, prompt: str, difficulty: str, domain: str, weak_concepts: Optional[List[str]] = None, db_session: Optional[Any] = None) -> Dict[str, Any]:
        """
        Must return a dict with keys:
        title, topic, description, world_name, story_preview, opening_scene,
        ending_scene, learning_objectives (list[str]), chapters (list[dict]),
        final_challenge (dict)
        """
        raise NotImplementedError
