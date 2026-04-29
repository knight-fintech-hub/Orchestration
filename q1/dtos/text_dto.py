"""
Text processing DTOs (request/response models).
"""

from typing import Optional
from pydantic import Field
from q1.dtos import BaseDTO


class TextExtractionRequest(BaseDTO):
    """Request for text extraction (LLM processing)."""

    text: str = Field(..., description="Text input")
    chat_id: Optional[str] = Field(None, description="Session ID")
    max_new_tokens: int = Field(default=512, description="Max tokens to generate")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Temperature")
    top_p: float = Field(default=0.9, ge=0.0, le=1.0, description="Top-p")


class TextExtractionResponse(BaseDTO):
    """Response from text extraction."""

    final_answer: str = Field(..., description="LLM response")
    chat_id: str = Field(..., description="Session ID")
    route: str = Field(..., description="Intent route")
    understanding: str = Field("", description="CoT understanding")
    thinking_steps: list = Field(default_factory=list, description="Reasoning steps")
    tokens_used: int = Field(0, description="Tokens consumed")


class TextToSpeechRequest(BaseDTO):
    """Request for text-to-speech."""

    text: str = Field(..., description="Text to synthesize")
    language: str = Field(default="en", description="Language code")
    speed: float = Field(default=1.0, ge=0.3, le=4.0, description="Speech speed")
    gender: str = Field(default="FEMALE", description="Voice gender")
    chat_id: Optional[str] = Field(None, description="Session ID")


class SpeechResponse(BaseDTO):
    """Response with speech audio."""

    audio_bytes: bytes = Field(..., description="Audio file content")
    content_type: str = Field(..., description="Audio MIME type")
    llm_response: str = Field(..., description="Text that was synthesized")
    chat_id: str = Field(..., description="Session ID")
