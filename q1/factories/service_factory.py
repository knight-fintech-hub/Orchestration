"""
Service Factory.
Creates and wires up service instances with dependencies.
"""

import logging
from q1.factories import AdapterFactory
from q1.services.ttt_orchestrator import TTTOrchestrator
from q1.factories.config import QWEN_MODEL_PATH

logger = logging.getLogger(__name__)


class ServiceFactory:
    """Factory for creating application services."""

    _orchestrator: TTTOrchestrator = None
    _adapters: dict = None

    @classmethod
    def initialize(cls):
        """Initialize all singletons and adapters."""
        logger.info("Initializing ServiceFactory")

        # Create orchestrator (singleton)
        cls._orchestrator = TTTOrchestrator(model_path=QWEN_MODEL_PATH)

        # Create adapters
        cls._adapters = {
            "stt": AdapterFactory.create_stt_adapter(),
            "tts": AdapterFactory.create_tts_adapter(),
            "llm": AdapterFactory.create_llm_adapter(cls._orchestrator),
        }

    @classmethod
    def get_orchestrator(cls) -> TTTOrchestrator:
        """Get TTT Orchestrator singleton."""
        if cls._orchestrator is None:
            cls.initialize()
        return cls._orchestrator

    @classmethod
    def get_stt_adapter(cls):
        """Get STT adapter."""
        if cls._adapters is None:
            cls.initialize()
        return cls._adapters["stt"]

    @classmethod
    def get_tts_adapter(cls):
        """Get TTS adapter."""
        if cls._adapters is None:
            cls.initialize()
        return cls._adapters["tts"]

    @classmethod
    def get_llm_adapter(cls):
        """Get LLM adapter."""
        if cls._adapters is None:
            cls.initialize()
        return cls._adapters["llm"]

    @classmethod
    def get_adapters(cls) -> dict:
        """Get all adapters."""
        if cls._adapters is None:
            cls.initialize()
        return cls._adapters
