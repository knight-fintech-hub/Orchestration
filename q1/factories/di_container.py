"""
Dependency Injection Container.
Centralizes object creation and dependency resolution.
"""

import logging
from typing import Dict, Any
from q1.factories.service_factory import ServiceFactory
from q1.repositories.session_repository import SessionRepository
from q1.repositories.conversation_repository import ConversationRepository
from q1.services import TextService
from q1.services.audio_service import AudioService
from q1.services.speech_service import SpeechService
from q1.services.pipeline_service import VoicePipelineService

logger = logging.getLogger(__name__)




class DIContainer:
    """
    Dependency Injection Container.
    Manages singletons and provides dependency resolution.
    """

    _instance = None
    _services: Dict[str, Any] = {}

    def __new__(cls):
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    



    def _initialize(self):
        """Initialize all services and dependencies."""
        logger.info("Initializing DI Container")

        # Initialize factories
        ServiceFactory.initialize()

        # Repositories (singletons)
        self._services["session_repo"] = SessionRepository()
        self._services["conversation_repo"] = ConversationRepository()

        # Adapters
        self._services["stt_adapter"] = ServiceFactory.get_stt_adapter()
        self._services["tts_adapter"] = ServiceFactory.get_tts_adapter()
        self._services["llm_adapter"] = ServiceFactory.get_llm_adapter()

        # Orchestrators
        self._services["orchestrator"] = ServiceFactory.get_orchestrator()

        # Services
        self._services["text_service"] = TextService(
            llm_adapter=self._services["llm_adapter"],
            session_repo=self._services["session_repo"],
            conversation_repo=self._services["conversation_repo"],
        )

        self._services["audio_service"] = AudioService(
            stt_adapter=self._services["stt_adapter"],
            llm_adapter=self._services["llm_adapter"],
            session_repo=self._services["session_repo"],
            conversation_repo=self._services["conversation_repo"],
        )

        self._services["speech_service"] = SpeechService(
            llm_adapter=self._services["llm_adapter"],
            tts_adapter=self._services["tts_adapter"],
            session_repo=self._services["session_repo"],
            conversation_repo=self._services["conversation_repo"],
        )

        self._services["pipeline_service"] = VoicePipelineService(
            stt_adapter=self._services["stt_adapter"],
            llm_adapter=self._services["llm_adapter"],
            tts_adapter=self._services["tts_adapter"],
            session_repo=self._services["session_repo"],
            conversation_repo=self._services["conversation_repo"],
        )

        logger.info("DI Container initialized")

    def get_service(self, service_name: str) -> Any:
        """
        Resolve a service by name.

        Args:
            service_name: Name of the service

        Returns:
            Service instance

        Raises:
            KeyError: If service not found
        """
        if service_name not in self._services:
            raise KeyError(f"Service '{service_name}' not found in DI container")
        return self._services[service_name]

    def get_text_service(self) -> TextService:
        """Get text service."""
        return self.get_service("text_service")

    def get_audio_service(self) -> AudioService:
        """Get audio service."""
        return self.get_service("audio_service")

    def get_speech_service(self) -> SpeechService:
        """Get speech service."""
        return self.get_service("speech_service")

    def get_pipeline_service(self) -> VoicePipelineService:
        """Get voice pipeline service."""
        return self.get_service("pipeline_service")

    def get_orchestrator(self):
        """Get TTT Orchestrator."""
        return self.get_service("orchestrator")

    def get_session_repo(self) -> SessionRepository:
        """Get session repository."""
        return self.get_service("session_repo")

    def get_conversation_repo(self) -> ConversationRepository:
        """Get conversation repository."""
        return self.get_service("conversation_repo")

    def get_adapters(self) -> Dict[str, Any]:
        """Get all adapters."""
        return {
            "stt": self._services["stt_adapter"],
            "tts": self._services["tts_adapter"],
            "llm": self._services["llm_adapter"],
        }

    def reset(self):
        """Reset container (useful for testing)."""
        logger.info("Resetting DI Container")
        self._services.clear()
        self._initialize()


# Global container instance
container = DIContainer()
