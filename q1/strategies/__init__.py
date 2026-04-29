"""
Strategy Pattern implementations.
Define pluggable interfaces for STT, TTS, and LLM.
"""

from abc import ABC, abstractmethod
from typing import Optional, AsyncIterator, Tuple


# ============================================================================
# STT Strategy
# ============================================================================

class STTStrategy(ABC):
    """Interface for Speech-to-Text implementations."""

    @abstractmethod
    async def transcribe(
        self,
        audio_path: str,
        language: str = "en",
        sample_rate: int = 16000,
    ) -> str:
        """Transcribe audio to text."""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if service is available."""
        pass


# ============================================================================
# TTS Strategy
# ============================================================================

class TTSStrategy(ABC):
    """Interface for Text-to-Speech implementations."""

    @abstractmethod
    async def synthesize(
        self,
        text: str,
        language: str = "en",
        speed: float = 1.0,
        gender: str = "FEMALE",
    ) -> Tuple[bytes, str]:
        """Synthesize text to speech. Returns (audio_bytes, content_type)."""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if service is available."""
        pass


# ============================================================================
# LLM Strategy
# ============================================================================

class LLMStrategy(ABC):
    """Interface for Large Language Model implementations."""

    @abstractmethod
    async def chat(
        self,
        text: str,
        chat_id: Optional[str] = None,
        max_new_tokens: int = 512,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> dict:
        """Chat with LLM. Returns response dict."""
        pass

    @abstractmethod
    async def chat_stream(
        self,
        text: str,
        chat_id: Optional[str] = None,
        max_new_tokens: int = 512,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> AsyncIterator[str]:
        """Chat with LLM (streaming). Yields tokens."""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if service is available."""
        pass
