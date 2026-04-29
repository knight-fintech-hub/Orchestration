"""
Session Repository.
Manages chat session persistence using the database layer.
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import q1.repositories.db as db
from q1.repositories import BaseRepository

logger = logging.getLogger(__name__)


class SessionRepository(BaseRepository):
    """Repository for chat session operations."""

    def __init__(self):
        """Initialize repository and ensure DB is initialized."""
        db.init_db()

    def create(self, chat_id: str) -> Dict[str, Any]:
        """
        Create a new session.

        Args:
            chat_id: Unique session ID

        Returns:
            Session dict
        """
        logger.info(f"Creating session: {chat_id}")
        db.create_session(chat_id)
        return {"chat_id": chat_id, "created_at": datetime.now().isoformat()}

    def read(self, chat_id: str) -> Optional[Dict[str, Any]]:
        """
        Read session by ID.

        Args:
            chat_id: Session ID

        Returns:
            Session data or None if not found
        """
        if self.exists(chat_id):
            messages = db.get_messages(chat_id)
            return {
                "chat_id": chat_id,
                "message_count": len(messages),
                "messages": messages,
            }
        return None

    def update(self, chat_id: str, entity: Dict[str, Any]) -> bool:
        """Update session (touches updated_at timestamp)."""
        if self.exists(chat_id):
            db.touch_session(chat_id)
            return True
        return False

    def delete(self, chat_id: str) -> bool:
        """Delete session and all related messages."""
        logger.info(f"Deleting session: {chat_id}")
        return db.delete_session(chat_id)

    def list(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """List all sessions."""
        logger.info(f"Listing sessions (limit={limit}, offset={offset})")
        sessions = db.list_sessions()
        return sessions[offset : offset + limit]

    def exists(self, chat_id: str) -> bool:
        """Check if session exists."""
        return db.session_exists(chat_id)

    def get_or_create(self, chat_id: Optional[str] = None) -> str:
        """
        Get existing session or create new one.

        Args:
            chat_id: Optional session ID

        Returns:
            Chat ID (new or existing)
        """
        if chat_id and self.exists(chat_id):
            logger.info(f"Using existing session: {chat_id}")
            return chat_id

        import uuid
        new_chat_id = chat_id or str(uuid.uuid4())
        self.create(new_chat_id)
        logger.info(f"Created new session: {new_chat_id}")
        return new_chat_id
