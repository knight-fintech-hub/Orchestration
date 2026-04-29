"""
Speech-to-Text (STT) Adapter for Smallest AI API.
Encapsulates Smallest AI STT client.
"""

import logging
from typing import Optional
from q1.adapters.stt_client import transcribe_audio
from q1.adapters import BaseAdapter

logger = logging.getLogger(__name__)


class STTAdapter(BaseAdapter):
    """Adapter for Smallest AI Speech-to-Text service."""

    def __init__(self, api_key: str):
        """
        Initialize STT adapter.

        Args:
            api_key: Smallest AI API key
        """
        if not api_key or api_key == "YOUR_API_KEY_HERE":
            raise ValueError("SMALLEST_AI_API_KEY is not configured")
        self.api_key = api_key

    async def transcribe(
        self,
        audio_path: str,
        language: str = "en",
        sample_rate: int = 16000,
        encoding: str = "linear16",
    ) -> str:
        """
        Transcribe audio file to text.

        Args:
            audio_path: Path to audio file
            language: Language code (e.g., 'en', 'hi')
            sample_rate: Sample rate in Hz
            encoding: Audio encoding

        Returns:
            Transcribed text

        Raises:
            FileNotFoundError: If audio file doesn't exist
            RuntimeError: If transcription fails
        """
        try:
            logger.info(f"[STT] Transcribing: {audio_path} (language={language})")
            transcript = await transcribe_audio(
                audio_path=audio_path,
                api_key=self.api_key,
                language=language,
                sample_rate=sample_rate,
                encoding=encoding,
            )
            logger.info(f"[STT] Success: {transcript[:100]}")
            return transcript
        except FileNotFoundError:
            raise
        except Exception as e:
            logger.error(f"[STT] Error: {e}", exc_info=True)
            raise RuntimeError(f"STT failed: {e}") from e

    async def health_check(self) -> bool:
        """Check if STT service is available."""
        # For now, just return True if API key is set
        return bool(self.api_key)
