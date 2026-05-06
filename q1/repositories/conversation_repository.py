"""
Conversation Repository.
Manages conversation history (user message + assistant response pairs).
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import q1.repositories.db as db
from q1.repositories import BaseRepository

logger = logging.getLogger(__name__)


class ConversationRepository(BaseRepository):
    """Repository for conversation history."""

    def __init__(self):
        """Initialize repository and ensure DB is initialized."""
        db.init_db()

    def create(self, chat_id: str, user_content: str, assistant_content: str, user_id: str = None) -> Dict[str, Any]:
        """
        Create a new conversation turn (user message + assistant response).

        Args:
            chat_id: Session ID
            user_content: User's message
            assistant_content: Assistant's response
            user_id: Optional user ID from auth

        Returns:
            Conversation record
        """
        logger.info(f"Recording conversation: {chat_id}")
        db.add_conversation(chat_id, user_content, assistant_content, user_id)
        return {
            "chat_id": chat_id,
            "user_content": user_content,
            "assistant_content": assistant_content,
            "timestamp": datetime.now().isoformat(),
        }

    def read(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """Not used for conversation (no individual ID lookup)."""
        raise NotImplementedError("Use list_by_session instead")

    def update(self, conversation_id: str, entity: Dict[str, Any]) -> bool:
        """Conversations are immutable — not updatable."""
        return False

    def delete(self, conversation_id: str) -> bool:
        """Delete by chat_id (all conversations in that session)."""
        logger.info(f"Deleting conversations for session: {conversation_id}")
        return db.delete_session(conversation_id)

    def list(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Not used for conversation (list by session instead)."""
        raise NotImplementedError("Use list_by_session instead")

    def exists(self, conversation_id: str) -> bool:
        """Check if session exists."""
        return db.session_exists(conversation_id)

    def list_by_session(self, chat_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        List conversation history for a session.

        Args:
            chat_id: Session ID
            limit: Max messages to return

        Returns:
            List of messages
        """
        logger.info(f"Getting conversation history: {chat_id} (limit={limit})")
        return db.get_messages(chat_id, limit=limit)

    def add_message(self, chat_id: str, role: str, content: str) -> None:
        """
        Add individual message to conversation.

        Args:
            chat_id: Session ID
            role: 'user' or 'assistant'
            content: Message content
        """
        logger.info(f"Adding message: {chat_id} -> {role}")
        db.add_message(chat_id, role, content)
