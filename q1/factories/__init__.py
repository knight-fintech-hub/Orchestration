"""
Adapter Factory.
Creates and configures adapter instances.
"""

import logging
from q1.adapters.stt_adapter import STTAdapter
from q1.adapters.tts_adapter import TTSAdapter
from q1.adapters.llm_adapter import LLMAdapter
from q1.factories.config import SMALLEST_AI_API_KEY, DEVNAGRI_API_KEY
from q1.services.ttt_orchestrator import TTTOrchestrator

logger = logging.getLogger(__name__)


class AdapterFactory:
    """Factory for creating adapters with validated configuration."""

    @staticmethod
    def create_stt_adapter() -> STTAdapter:
        """
        Create STT adapter.

        Returns:
            Configured STT adapter

        Raises:
            ValueError: If API key not configured
        """
        logger.info("Creating STT adapter")
        return STTAdapter(api_key=SMALLEST_AI_API_KEY)

    @staticmethod
    def create_tts_adapter() -> TTSAdapter:
        """
        Create TTS adapter.

        Returns:
            Configured TTS adapter

        Raises:
            ValueError: If API key not configured
        """
        logger.info("Creating TTS adapter")
        return TTSAdapter(api_key=DEVNAGRI_API_KEY)

    @staticmethod
    def create_llm_adapter(orchestrator: TTTOrchestrator) -> LLMAdapter:
        """
        Create LLM adapter.

        Args:
            orchestrator: TTT Orchestrator instance

        Returns:
            Configured LLM adapter
        """
        logger.info("Creating LLM adapter")
        return LLMAdapter(orchestrator=orchestrator)
