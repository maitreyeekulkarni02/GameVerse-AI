"""
Video provider abstraction.

DemoVideoProvider deterministically builds a short story-style explainer
"video specification" (script + scenes + narration + captions) from the
game's chapters, with NO external video rendering API required. If a real
VIDEO_PROVIDER is later configured, it can consume this same specification
to render an actual video file.
"""
from typing import Any, Dict, List

from app.core.config import settings


class DemoVideoProvider:
    name = "demo"

    def generate_video_spec(self, game_title: str, topic: str, chapters: List[Dict[str, Any]]) -> Dict[str, Any]:
        scenes = []
        transitions = ["fade", "slide", "zoom", "dissolve", "cut"]

        # Intro scene
        scenes.append({
            "scene_number": 1,
            "duration": 8,
            "visual_description": f"A wide establishing shot of the world of '{game_title}', "
                                   f"introducing the setting and the mission ahead.",
            "narration": f"Welcome to {game_title}. This is the story of {topic}, "
                         f"waiting to be understood.",
            "caption": f"Welcome to {game_title}",
            "concept": "introduction",
            "transition": "fade",
        })

        # One scene per chapter concept, using the chapter's own story text
        for idx, chapter in enumerate(chapters):
            scene_number = idx + 2
            scenes.append({
                "scene_number": scene_number,
                "duration": 10,
                "visual_description": f"A scene depicting '{chapter['title']}', visually "
                                       f"illustrating the concept of {chapter['concept']}.",
                "narration": chapter["story_text"][:220],
                "caption": chapter["title"],
                "concept": chapter["concept"],
                "transition": transitions[idx % len(transitions)],
            })

        # Outro scene
        scenes.append({
            "scene_number": len(scenes) + 1,
            "duration": 6,
            "visual_description": f"A triumphant closing shot as the world of '{game_title}' "
                                   f"is restored, hinting at the adventure to come.",
            "narration": f"Are you ready to master {topic}? Your adventure begins now.",
            "caption": "Your adventure begins now.",
            "concept": "conclusion",
            "transition": "fade",
        })

        script = "\n\n".join(f"[Scene {s['scene_number']}] {s['narration']}" for s in scenes)
        narration = " ".join(s["narration"] for s in scenes)
        captions = [s["caption"] for s in scenes]
        duration_seconds = sum(s["duration"] for s in scenes)

        return {
            "title": f"{game_title}: A Story of {topic}",
            "duration_seconds": duration_seconds,
            "script": script,
            "scenes": scenes,
            "narration": narration,
            "captions": captions,
            "provider": "demo",
            "video_url": "",  # No real video file rendered in demo mode
            "thumbnail_url": "",
        }


def get_video_provider() -> DemoVideoProvider:
    # A real provider would be selected here based on settings.VIDEO_PROVIDER.
    # It is intentionally always the deterministic demo provider unless a
    # fully configured external provider is available, per the "local-first,
    # no mandatory paid service" architecture principle.
    return DemoVideoProvider()
