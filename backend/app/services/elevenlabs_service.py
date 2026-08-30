import os
import hashlib
import logging
from typing import Dict, Any
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)

# Default ElevenLabs voice ID (e.g., "21m00Tcm4TlvDq8ikWAM" - Rachel)
DEFAULT_VOICE_ID = "21m00Tcm4TlvDq8ikWAM"
AUDIO_CACHE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../data/audio"))

os.makedirs(AUDIO_CACHE_DIR, exist_ok=True)

def generate_mentor_audio(text: str, voice_id: str = DEFAULT_VOICE_ID) -> Dict[str, Any]:
    """
    Generates text-to-speech audio using ElevenLabs API if key is available.
    Caches output audio files locally to conserve API credits.
    Returns metadata dict containing audio availability, text, and cached local URL.
    """
    if not settings.ELEVENLABS_API_KEY:
        logger.info("ELEVENLABS_API_KEY not configured. Falling back to text-only AI Mentor.")
        return {"available": False, "audio_url": "", "text": text}

    # Generate filename hash based on text content
    text_hash = hashlib.md5(text.encode("utf-8")).hexdigest()
    audio_filename = f"mentor_{text_hash}.mp3"
    audio_filepath = os.path.join(AUDIO_CACHE_DIR, audio_filename)

    # Return cached audio if already generated
    if os.path.exists(audio_filepath):
        logger.info("Serving cached ElevenLabs audio: %s", audio_filename)
        return {"available": True, "audio_url": f"/api/audio/{audio_filename}", "text": text}

    try:
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": settings.ELEVENLABS_API_KEY
        }
        payload = {
            "text": text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        }
        response = httpx.post(url, json=payload, headers=headers, timeout=15.0)
        if response.status_code == 200:
            with open(audio_filepath, "wb") as f:
                f.write(response.content)
            logger.info("Successfully generated and cached ElevenLabs audio: %s", audio_filename)
            return {"available": True, "audio_url": f"/api/audio/{audio_filename}", "text": text}
        else:
            logger.error("ElevenLabs API returned error %d: %s", response.status_code, response.text)
    except Exception as exc:
        logger.error("Exception during ElevenLabs audio generation: %s", exc, exc_info=True)

    return {"available": False, "audio_url": "", "text": text}
