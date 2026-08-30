"""
Presents story content in the cinematic sequence the frontend needs:
story preview -> opening scene -> chapter story beats -> ending scene.
Kept as a thin, explicit service so the story presentation contract is
clear and independent of gameplay logic.
"""
from typing import Any, Dict

from app.models.game import Game


def build_story_preview_payload(game: Game) -> Dict[str, Any]:
    return {
        "game_id": game.id,
        "title": game.title,
        "world_name": game.world_name,
        "story_preview": game.story_preview,
        "opening_scene": game.opening_scene,
    }


def build_story_ending_payload(game: Game) -> Dict[str, Any]:
    return {
        "game_id": game.id,
        "title": game.title,
        "ending_scene": game.ending_scene,
    }
