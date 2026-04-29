"""
SQL Server persistence for TTT chat sessions.
"""

import pyodbc
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=KFTAPPSVR\\KFTSQLSVR;"
    "DATABASE=PY_DB;"
    "UID=ds.user;"
    "PWD=ds@12435"
)


import queue
import contextlib

class ConnectionPool:
    def __init__(self, conn_str: str, max_size: int = 20):
        self.conn_str = conn_str
        self.pool = queue.Queue(max_size)
        self.max_size = max_size
        self._size = 0

    def get_connection(self):
        try:
            return self.pool.get(block=False)
        except queue.Empty:
            if self._size < self.max_size:
                self._size += 1
                return pyodbc.connect(self.conn_str, autocommit=False)
            return self.pool.get(block=True)

    def release_connection(self, conn):
        self.pool.put(conn)

    @contextlib.contextmanager
    def connection(self):
        conn = self.get_connection()
        try:
            yield conn
        finally:
            self.release_connection(conn)

    @contextlib.asynccontextmanager
    async def async_connection(self):
        """Asynchronous wrapper for the connection pool."""
        loop = asyncio.get_event_loop()
        conn = await loop.run_in_executor(None, self.get_connection)
        try:
            yield conn
        finally:
            await loop.run_in_executor(None, self.release_connection, conn)

pool = ConnectionPool(CONN_STR)

def get_conn() -> pyodbc.Connection:
    return pyodbc.connect(CONN_STR, autocommit=False)

def init_db():
    """Create tables if they don't exist."""
    with pool.connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (
                SELECT * FROM sysobjects WHERE name='ttt_sessions' AND xtype='U'
            )
            CREATE TABLE ttt_sessions (
                chat_id     NVARCHAR(64)  PRIMARY KEY,
                created_at  DATETIME      NOT NULL DEFAULT GETDATE(),
                updated_at  DATETIME      NOT NULL DEFAULT GETDATE()
            )
        """)
        cursor.execute("""
            IF NOT EXISTS (
                SELECT * FROM sysobjects WHERE name='ttt_messages' AND xtype='U'
            )
            CREATE TABLE ttt_messages (
                id          INT           IDENTITY(1,1) PRIMARY KEY,
                chat_id     NVARCHAR(64)  NOT NULL,
                role        NVARCHAR(16)  NOT NULL,
                content     NVARCHAR(MAX) NOT NULL,
                timestamp   DATETIME      NOT NULL DEFAULT GETDATE(),
                FOREIGN KEY (chat_id) REFERENCES ttt_sessions(chat_id)
            )
        """)
        cursor.execute("""
            IF NOT EXISTS (
                SELECT * FROM sysobjects WHERE name='ttt_conversations' AND xtype='U'
            )
            CREATE TABLE ttt_conversations (
                id                  INT           IDENTITY(1,1) PRIMARY KEY,
                chat_id             NVARCHAR(64)  NOT NULL,
                user_role           NVARCHAR(16)  NOT NULL DEFAULT 'user',
                user_content        NVARCHAR(MAX) NOT NULL,
                assistant_role      NVARCHAR(16)  NOT NULL DEFAULT 'assistant',
                assistant_content   NVARCHAR(MAX) NOT NULL,
                timestamp           DATETIME      NOT NULL DEFAULT GETDATE(),
                FOREIGN KEY (chat_id) REFERENCES ttt_sessions(chat_id)
            )
        """)
        conn.commit()


# ---------------------------------------------------------------------------
# Session ops
# ---------------------------------------------------------------------------

def create_session(chat_id: str):
    now = datetime.now()
    with pool.connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (SELECT 1 FROM ttt_sessions WHERE chat_id = ?)
            INSERT INTO ttt_sessions (chat_id, created_at, updated_at)
            VALUES (?, ?, ?)
        """, chat_id, chat_id, now, now)
        conn.commit()


def touch_session(chat_id: str):
    with pool.connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE ttt_sessions SET updated_at = ? WHERE chat_id = ?",
            datetime.now(), chat_id
        )
        conn.commit()


def session_exists(chat_id: str) -> bool:
    with pool.connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM ttt_sessions WHERE chat_id = ?", chat_id)
        return cursor.fetchone() is not None


def list_sessions() -> List[Dict[str, Any]]:
    with pool.connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                s.chat_id,
                s.created_at,
                s.updated_at,
                COUNT(m.id) AS message_count,
                MIN(CASE WHEN m.role = 'user' THEN m.content END) AS first_message
            FROM ttt_sessions s
            LEFT JOIN ttt_messages m ON s.chat_id = m.chat_id
            GROUP BY s.chat_id, s.created_at, s.updated_at
            ORDER BY s.updated_at DESC
        """)
        rows = cursor.fetchall()

    result = []
    for r in rows:
        title = (r.first_message or "")[:60]
        result.append({
            "chat_id": r.chat_id,
            "title": title,
            "message_count": r.message_count,
            "created_at": r.created_at.isoformat(),
            "updated_at": r.updated_at.isoformat(),
        })
    return result


def delete_session(chat_id: str) -> bool:
    with pool.connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM ttt_messages WHERE chat_id = ?", chat_id)
        cursor.execute("DELETE FROM ttt_sessions WHERE chat_id = ?", chat_id)
        conn.commit()
        return cursor.rowcount > 0


# ---------------------------------------------------------------------------
# Message ops
# ---------------------------------------------------------------------------

def add_message(chat_id: str, role: str, content: str):
    now = datetime.now()
    with pool.connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO ttt_messages (chat_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
            chat_id, role, content, now
        )
        conn.commit()
    touch_session(chat_id)


def add_conversation(chat_id: str, user_content: str, assistant_content: str):
    """Store one row per turn — user + assistant content together."""
    now = datetime.now()
    with pool.connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO ttt_conversations 
               (chat_id, user_role, user_content, assistant_role, assistant_content, timestamp) 
               VALUES (?, ?, ?, ?, ?, ?)""",
            chat_id, "user", user_content, "assistant", assistant_content, now
        )
        conn.commit()
    touch_session(chat_id)


def get_messages(chat_id: str, limit: int = 20) -> List[Dict[str, Any]]:
    with pool.connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT role, content, timestamp
            FROM (
                SELECT TOP (?) role, content, timestamp, id
                FROM ttt_messages
                WHERE chat_id = ?
                ORDER BY id DESC
            ) sub
            ORDER BY id ASC
        """, limit, chat_id)
        rows = cursor.fetchall()

    return [
        {"role": r.role, "content": r.content, "timestamp": r.timestamp.isoformat()}
        for r in rows
    ]
