"""
Speech Synthesis Service.
Handles text-to-speech operations.
"""

import logging
from typing import Optional
from q1.adapters.llm_adapter import LLMAdapter
from q1.adapters.tts_adapter import TTSAdapter
from q1.repositories.session_repository import SessionRepository
from q1.repositories.conversation_repository import ConversationRepository
from q1.dtos.text_dto import TextToSpeechRequest, SpeechResponse

logger = logging.getLogger(__name__)


class SpeechService:
    """Service for text-to-speech synthesis."""

    def __init__(
        self,
        llm_adapter: LLMAdapter,
        tts_adapter: TTSAdapter,
        session_repo: SessionRepository,
        conversation_repo: ConversationRepository,
    ):
        """
        Initialize speech service.

        Args:
            llm_adapter: LLM adapter
            tts_adapter: TTS adapter
            session_repo: Session repository
            conversation_repo: Conversation repository
        """
        self.llm = llm_adapter
        self.tts = tts_adapter
        self.session_repo = session_repo
        self.conversation_repo = conversation_repo

    async def synthesize_speech(self, request: TextToSpeechRequest) -> SpeechResponse:
        """
        Synthesize speech from text (LLM → TTS).

        Args:
            request: Text-to-speech request

        Returns:
            Response with audio and metadata
        """
        logger.info(f"SpeechService.synthesize_speech: {request.text[:50]}...")

        # Get or create session
        chat_id = self.session_repo.get_or_create(request.chat_id)

        try:
            # Step 1: Get LLM response
            logger.info("[Speech] Step 1: LLM inference")
            llm_result = await self.llm.chat(
                text=request.text,
                chat_id=chat_id,
            )
            llm_text = llm_result.get("final_answer", "")

            # Step 2: Synthesize speech
            logger.info("[Speech] Step 2: TTS synthesis")
            audio_bytes, content_type = await self.tts.synthesize(
                text=llm_text,
                language=request.language,
                speed=request.speed,
                gender=request.gender,
            )

            # Record conversation
            self.conversation_repo.add_message(chat_id, "user", request.text)
            self.conversation_repo.add_message(chat_id, "assistant", llm_text)

            # Build response
            return SpeechResponse(
                audio_bytes=audio_bytes,
                content_type=content_type,
                llm_response=llm_text,
                chat_id=chat_id,
            )
        except Exception as e:
            logger.error(f"SpeechService.synthesize_speech failed: {e}", exc_info=True)
            raise
