from typing import List, Dict, Any

from sqlalchemy.orm import Session

from app.models.video import Video, VideoStatus
from app.models.game import Game
from app.providers.video_provider import get_video_provider


def generate_video_for_game(db: Session, game: Game, chapters_data: List[Dict[str, Any]]) -> Video:
    provider = get_video_provider()
    spec = provider.generate_video_spec(game.title, game.topic, chapters_data)

    video = Video(
        game_id=game.id,
        title=spec["title"],
        duration_seconds=spec["duration_seconds"],
        script=spec["script"],
        scenes=spec["scenes"],
        narration=spec["narration"],
        captions=spec["captions"],
        status=VideoStatus.READY,
        provider=spec["provider"],
        video_url=spec["video_url"],
        thumbnail_url=spec["thumbnail_url"],
    )
    db.add(video)
    db.commit()
    db.refresh(video)
    return video
