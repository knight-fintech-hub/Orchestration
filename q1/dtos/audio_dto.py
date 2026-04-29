"""
Audio processing DTOs (request/response models).
"""

from typing import Optional
from pydantic import Field
from q1.dtos import BaseDTO


class AudioExtractionRequest(BaseDTO):
    """Request for audio extraction (STT → LLM)."""

    audio_path: str = Field(..., description="Path to audio file")
    language: str = Field(default="en", description="Language code")
    sample_rate: int = Field(default=16000, description="Sample rate in Hz")
    chat_id: Optional[str] = Field(None, description="Session ID")


class VoicePipelineRequest(BaseDTO):
    """Request for full voice pipeline (STT → LLM → TTS)."""

    audio_path: str = Field(..., description="Path to audio file")
    language: str = Field(default="en", description="Language code")
    speed: float = Field(default=1.0, ge=0.3, le=4.0, description="TTS speed")
    gender: str = Field(default="FEMALE", description="Voice gender")
    sample_rate: int = Field(default=16000, description="Sample rate in Hz")
    chat_id: Optional[str] = Field(None, description="Session ID")


class AudioExtractionResponse(BaseDTO):
    """Response from audio extraction."""

    transcript: str = Field(..., description="Transcribed text")
    final_answer: str = Field(..., description="LLM response")
    chat_id: str = Field(..., description="Session ID")
    route: str = Field(..., description="Intent route")
    understanding: str = Field("", description="CoT understanding")
    thinking_steps: list = Field(default_factory=list, description="Reasoning steps")


class VoicePipelineResponse(BaseDTO):
    """Response from voice pipeline."""

    audio_bytes: bytes = Field(..., description="Audio file content")
    content_type: str = Field(..., description="Audio MIME type")
    transcript: str = Field(..., description="Transcribed text")
    llm_response: str = Field(..., description="LLM response")
    chat_id: str = Field(..., description="Session ID")
