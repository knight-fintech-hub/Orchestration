from __future__ import annotations
"""
Text Processing Service.
Handles text extraction and LLM chat operations.
"""

import logging
import os
from typing import Optional, TYPE_CHECKING
if TYPE_CHECKING:
    from q1.adapters.llm_adapter import LLMAdapter
from q1.repositories.session_repository import SessionRepository
from q1.repositories.conversation_repository import ConversationRepository
from q1.dtos.text_dto import TextExtractionRequest, TextExtractionResponse

logger = logging.getLogger(__name__)


class TextService:
    """Service for text extraction and LLM chat."""

    def __init__(
        self,
        llm_adapter: LLMAdapter,
        session_repo: SessionRepository,
        conversation_repo: ConversationRepository,
    ):
        """
        Initialize text service.

        Args:
            llm_adapter: LLM adapter
            session_repo: Session repository
            conversation_repo: Conversation repository
        """
        self.llm = llm_adapter
        self.session_repo = session_repo
        self.conversation_repo = conversation_repo

    async def extract_text(self, request: TextExtractionRequest) -> TextExtractionResponse:
        """
        Extract information from text using LLM.

        Args:
            request: Text extraction request

        Returns:
            Response with LLM output
        """
        logger.info(f"TextService.extract_text: {request.text[:50]}...")

        # Get or create session
        import asyncio
        chat_id = await asyncio.to_thread(self.session_repo.get_or_create, request.chat_id)

        try:
            # Call LLM
            result = await self.llm.chat(
                text=request.text,
                chat_id=chat_id,
                max_new_tokens=request.max_new_tokens,
                temperature=request.temperature,
                top_p=request.top_p,
            )

            # Record conversation
            def record():
                self.conversation_repo.add_message(chat_id, "user", request.text)
                self.conversation_repo.add_message(chat_id, "assistant", result.get("final_answer", ""))
            
            await asyncio.to_thread(record)

            # Build response
            return TextExtractionResponse(
                final_answer=result.get("final_answer", ""),
                chat_id=chat_id,
                route=result.get("route", "general"),
                understanding=result.get("understanding", ""),
                thinking_steps=result.get("thinking_steps", []),
                tokens_used=result.get("tokens_used", 0),
            )
        except Exception as e:
            logger.error(f"TextService.extract_text failed: {e}", exc_info=True)
            raise
