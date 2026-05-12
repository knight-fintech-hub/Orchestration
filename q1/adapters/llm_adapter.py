"""
Large Language Model (LLM) Adapter for Qwen.
Encapsulates LLM inference via TTT Orchestrator.
"""

import logging
from typing import Optional, AsyncIterator
from q1.services.ttt_orchestrator import TTTOrchestrator
from q1.adapters import BaseAdapter

logger = logging.getLogger(__name__)



class LLMAdapter(BaseAdapter):
    """Adapter for Qwen LLM via TTT Orchestrator."""

    def __init__(self, orchestrator: TTTOrchestrator):
        """
        Initialize LLM adapter.

        Args:
            orchestrator: TTT Orchestrator instance
        """
        self.orchestrator = orchestrator

    async def chat(
        self,
        text: str,
        chat_id: Optional[str] = None,
        max_new_tokens: int = 512,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> dict:
        """
        Chat with LLM.

        Args:
            text: User input text
            chat_id: Session ID (optional)
            max_new_tokens: Max tokens to generate
            temperature: Sampling temperature
            top_p: Top-p sampling parameter

        Returns:
            Response dict with final_answer, chat_id, etc.

        Raises:
            RuntimeError: If inference fails
        """
        try:
            logger.info(f"[LLM] Chat request: {text[:50]}... (chat_id={chat_id})")
            result = await self.orchestrator.chat(
                user_text=text,
                chat_id=chat_id,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
            )
            logger.info(f"[LLM] Response: {result.get('final_answer', '')[:50]}...")
            return result
        except Exception as e:
            logger.error(f"[LLM] Error: {e}", exc_info=True)
            raise RuntimeError(f"LLM inference failed: {e}") from e

    async def chat_stream(
        self,
        text: str,
        chat_id: Optional[str] = None,
        max_new_tokens: int = 512,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> AsyncIterator[str]:
        """
        Chat with LLM (streaming).

        Args:
            text: User input text
            chat_id: Session ID (optional)
            max_new_tokens: Max tokens to generate
            temperature: Sampling temperature
            top_p: Top-p sampling parameter

        Yields:
            Token strings
        """
        logger.info(f"[LLM] Stream request: {text[:50]}... (chat_id={chat_id})")
        async for token in self.orchestrator.chat_stream(
            user_text=text,
            chat_id=chat_id,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
        ):
            yield token

    async def health_check(self) -> bool:
        """Check if LLM is available."""
        return self.orchestrator is not None
