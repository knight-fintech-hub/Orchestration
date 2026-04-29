"""
Voice Pipeline Service.
Handles full pipeline: Audio → STT → LLM → TTS → Audio.
"""

import logging
from typing import Optional
from q1.adapters.stt_adapter import STTAdapter
from q1.adapters.llm_adapter import LLMAdapter
from q1.adapters.tts_adapter import TTSAdapter
from q1.repositories.session_repository import SessionRepository
from q1.repositories.conversation_repository import ConversationRepository
from q1.dtos.audio_dto import VoicePipelineRequest, VoicePipelineResponse

logger = logging.getLogger(__name__)


class VoicePipelineService:
    """Service for full voice pipeline orchestration."""

    def __init__(
        self,
        stt_adapter: STTAdapter,
        llm_adapter: LLMAdapter,
        tts_adapter: TTSAdapter,
        session_repo: SessionRepository,
        conversation_repo: ConversationRepository,
    ):
        """
        Initialize voice pipeline service.

        Args:
            stt_adapter: STT adapter
            llm_adapter: LLM adapter
            tts_adapter: TTS adapter
            session_repo: Session repository
            conversation_repo: Conversation repository
        """
        self.stt = stt_adapter
        self.llm = llm_adapter
        self.tts = tts_adapter
        self.session_repo = session_repo
        self.conversation_repo = conversation_repo

    async def process_voice_pipeline(
        self, request: VoicePipelineRequest
    ) -> VoicePipelineResponse:
        """
        Process full voice pipeline: Audio → STT → LLM → TTS → Audio.

        Args:
            request: Voice pipeline request

        Returns:
            Response with output audio and metadata
        """
        logger.info(f"VoicePipelineService.process_voice_pipeline: {request.audio_path}")

        # Get or create session
        chat_id = self.session_repo.get_or_create(request.chat_id)

        try:
            # Step 1: Transcribe audio
            logger.info("[Pipeline] Step 1: STT transcription")
            transcript = await self.stt.transcribe(
                audio_path=request.audio_path,
                language=request.language,
                sample_rate=request.sample_rate,
            )

            if not transcript.strip():
                raise ValueError("STT returned empty transcript")

            # Step 2: LLM inference
            logger.info("[Pipeline] Step 2: LLM inference")
            llm_result = await self.llm.chat(
                text=transcript,
                chat_id=chat_id,
            )
            llm_text = llm_result.get("final_answer", "")

            # Step 3: TTS synthesis
            logger.info("[Pipeline] Step 3: TTS synthesis")
            audio_bytes, content_type = await self.tts.synthesize(
                text=llm_text,
                language=request.language,
                speed=request.speed,
                gender=request.gender,
            )

            # Record conversation
            self.conversation_repo.add_message(chat_id, "user", transcript)
            self.conversation_repo.add_message(chat_id, "assistant", llm_text)

            logger.info("[Pipeline] Complete")

            # Build response
            return VoicePipelineResponse(
                audio_bytes=audio_bytes,
                content_type=content_type,
                transcript=transcript,
                llm_response=llm_text,
                chat_id=chat_id,
            )
        except Exception as e:
            logger.error(f"VoicePipelineService.process_voice_pipeline failed: {e}", exc_info=True)
            raise
