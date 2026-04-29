"""
Voice pipeline service.
Coordinates STT → LLM → TTS end-to-end.
"""

import logging
import os
import tempfile
from typing import Dict, Tuple

from q1.adapters.stt_client import transcribe_audio
from q1.adapters.tts_service import synthesize_speech
from q1.services.ttt_orchestrator import TTTOrchestrator
from q1.factories.config import SMALLEST_AI_API_KEY

logger = logging.getLogger(__name__)


async def process_audio_to_text(
    audio_path: str,
    language: str = "en",
    sample_rate: int = 16000,
) -> str:
    """
    Transcribe audio file to text using Smallest AI STT.

    Args:
        audio_path: Path to audio file
        language: Language code
        sample_rate: Sample rate in Hz

    Returns:
        Transcribed text

    Raises:
        FileNotFoundError: If audio file doesn't exist
        ValueError: If STT API key not configured
        Exception: If transcription fails
    """
    if not SMALLEST_AI_API_KEY or SMALLEST_AI_API_KEY == "YOUR_API_KEY_HERE":
        raise ValueError("SMALLEST_AI_API_KEY is not configured")

    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    logger.info(f"[STT] Transcribing: {audio_path}")
    transcript = await transcribe_audio(
        audio_path=audio_path,
        api_key=SMALLEST_AI_API_KEY,
        language=language,
        sample_rate=sample_rate,
    )
    logger.info(f"[STT] Result: {transcript[:100]}")
    return transcript


async def process_voice_pipeline(
    audio_path: str,
    ttt: TTTOrchestrator,
    language: str = "en",
    speed: float = 1.0,
    gender: str = "FEMALE",
    sample_rate: int = 16000,
    chat_id: str | None = None,
) -> Dict:
    """
    Full pipeline: Audio → STT → LLM → TTS → Audio.

    Returns:
        {
            "audio_bytes": bytes,
            "content_type": str,
            "transcript": str,
            "llm_response": str,
            "chat_id": str,
        }
    """
    logger.info("[Pipeline] Starting voice pipeline")

    # Step 1: STT
    transcript = await process_audio_to_text(audio_path, language, sample_rate)
    if not transcript.strip():
        raise ValueError("STT returned empty transcript")

    # Step 2: LLM
    logger.info("[Pipeline] Step 2: LLM inference")
    llm_result = await ttt.chat(user_text=transcript, chat_id=chat_id)
    llm_text = llm_result.get("final_answer", "")
    chat_id = llm_result.get("chat_id")

    # Step 3: TTS
    logger.info("[Pipeline] Step 3: TTS synthesis")
    audio_bytes, content_type = await synthesize_speech(
        llm_text,
        language=language,
        speed=speed,
        gender=gender,
    )

    logger.info("[Pipeline] Complete")
    return {
        "audio_bytes": audio_bytes,
        "content_type": content_type,
        "transcript": transcript,
        "llm_response": llm_text,
        "chat_id": chat_id,
    }
