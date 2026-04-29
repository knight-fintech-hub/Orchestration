"""
Text-to-Speech (TTS) Adapter for Devnagri API.
Encapsulates Devnagri TTS client.
"""

import logging
from typing import Tuple
from q1.adapters.tts_service import synthesize_speech
from q1.adapters import BaseAdapter

logger = logging.getLogger(__name__)


class TTSAdapter(BaseAdapter):
    """Adapter for Devnagri Text-to-Speech service."""

    def __init__(self, api_key: str):
        """
        Initialize TTS adapter.

        Args:
            api_key: Devnagri API key
        """
        if not api_key:
            raise ValueError("DEVNAGRI_API_KEY is not configured")
        self.api_key = api_key

    async def synthesize(
        self,
        text: str,
        language: str = "en",
        speed: float = 1.0,
        gender: str = "FEMALE",
    ) -> Tuple[bytes, str]:
        """
        Synthesize speech from text.

        Args:
            text: Text to synthesize
            language: Language code (e.g., 'en', 'hi')
            speed: Speech speed (0.3-4.0)
            gender: Voice gender (MALE or FEMALE)

        Returns:
            (audio_bytes, content_type)

        Raises:
            ValueError: If API key not configured
            RuntimeError: If synthesis fails
        """
        try:
            logger.info(f"[TTS] Synthesizing: {text[:50]}... (language={language}, speed={speed})")
            audio_bytes, content_type = await synthesize_speech(
                text=text,
                language=language,
                speed=speed,
                gender=gender,
            )
            logger.info(f"[TTS] Success: {len(audio_bytes)} bytes")
            return audio_bytes, content_type
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"[TTS] Error: {e}", exc_info=True)
            raise RuntimeError(f"TTS failed: {e}") from e

    async def health_check(self) -> bool:
        """Check if TTS service is available."""
        return bool(self.api_key)
