"""
Text-to-Speech service.
Handles TTS requests to Devnagri API.
"""

import logging
import requests
from typing import Tuple

from q1.factories.config import DEVNAGRI_TTS_URL, DEVNAGRI_API_KEY

logger = logging.getLogger(__name__)


async def synthesize_speech(
    text: str,
    language: str = "en",
    speed: float = 1.0,
    gender: str = "FEMALE",
) -> Tuple[bytes, str]:
    """
    Synthesize speech from text using Devnagri TTS.

    Args:
        text: Text to synthesize
        language: Language code (en, hi, pa, etc.)
        speed: Speech speed (0.3 to 4.0)
        gender: Voice gender (MALE or FEMALE)

    Returns:
        (audio_bytes, content_type)

    Raises:
        ValueError: If Devnagri API key not configured
        requests.RequestException: If API call fails
    """
    if not DEVNAGRI_API_KEY:
        raise ValueError("DEVNAGRI_API_KEY is not configured")

    try:
        logger.info(f"Calling Devnagri TTS: language={language}, speed={speed}, gender={gender}")

        import asyncio
        loop = asyncio.get_event_loop()
        
        def call_tts():
            return requests.post(
                DEVNAGRI_TTS_URL,
                headers={
                    "accept": "application/json",
                    "access_token": DEVNAGRI_API_KEY,
                    "Content-Type": "application/json",
                },
                json={
                    "text": text,
                    "language": language,
                    "speed": speed,
                    "gender": gender,
                },
                timeout=30,
            )

        resp = await asyncio.to_thread(call_tts)
        resp.raise_for_status()

        content_type = resp.headers.get("Content-Type", "audio/mpeg")
        logger.info(f"TTS success: {len(resp.content)} bytes")
        return resp.content, content_type

    except requests.exceptions.RequestException as e:
        logger.error(f"TTS API failed: {e}", exc_info=True)
        raise
