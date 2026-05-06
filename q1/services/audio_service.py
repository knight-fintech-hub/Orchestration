"""
Audio Processing Service.
Handles audio extraction (STT → LLM).
"""

import logging
import os
import tempfile
from typing import Optional
from q1.adapters.stt_adapter import STTAdapter
from q1.adapters.llm_adapter import LLMAdapter
from q1.repositories.session_repository import SessionRepository
from q1.repositories.conversation_repository import ConversationRepository
from q1.dtos.audio_dto import AudioExtractionRequest, AudioExtractionResponse

logger = logging.getLogger(__name__)


class AudioService:
    """Service for audio extraction."""

    def __init__(
        self,
        stt_adapter: STTAdapter,
        llm_adapter: LLMAdapter,
        session_repo: SessionRepository,
        conversation_repo: ConversationRepository,
    ):
        """
        Initialize audio service.

        Args:
            stt_adapter: STT adapter
            llm_adapter: LLM adapter
            session_repo: Session repository
            conversation_repo: Conversation repository
        """
        self.stt = stt_adapter
        self.llm = llm_adapter
        self.session_repo = session_repo
        self.conversation_repo = conversation_repo

        
    async def extract_audio(self, request: AudioExtractionRequest) -> AudioExtractionResponse:
        """
        Extract information from audio (STT → LLM).

        Args:
            request: Audio extraction request

        Returns:
            Response with transcript and LLM output
        """
        logger.info(f"AudioService.extract_audio: {request.audio_path}")

        # Get or create session
        chat_id = self.session_repo.get_or_create(request.chat_id)

        try:
            # Step 1: Transcribe audio
            logger.info("[Audio] Step 1: STT transcription")
            transcript = await self.stt.transcribe(
                audio_path=request.audio_path,
                language=request.language,
                sample_rate=request.sample_rate,
            )

            if not transcript.strip():
                raise ValueError("STT returned empty transcript")

            # Step 2: Process with LLM
            logger.info("[Audio] Step 2: LLM processing")
            llm_result = await self.llm.chat(
                text=transcript,
                chat_id=chat_id,
            )

            # Record conversation
            self.conversation_repo.add_message(chat_id, "user", transcript)
            self.conversation_repo.add_message(chat_id, "assistant", llm_result.get("final_answer", ""))

            # Build response
            return AudioExtractionResponse(
                transcript=transcript,
                final_answer=llm_result.get("final_answer", ""),
                chat_id=chat_id,
                route=llm_result.get("route", "general"),
                understanding=llm_result.get("understanding", ""),
                thinking_steps=llm_result.get("thinking_steps", []),
            )
        except Exception as e:
            logger.error(f"AudioService.extract_audio failed: {e}", exc_info=True)
            raise
