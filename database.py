"""
GriefSync AI — Zero-Config SQLite Database & Session Persistence
=================================================================
Manages persistent storage of family context memory, conversation history, progress checklist,
and session restoration via unique Family IDs (e.g., FAM-8921).
"""

import os
import json
import sqlite3
import random
import string
import uuid
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "griefsync.db")


def get_db_connection():
    """Establish connection to SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialise SQLite database schema."""
    with get_db_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS family_sessions (
                session_code TEXT PRIMARY KEY,
                family_memory TEXT NOT NULL,
                progress TEXT NOT NULL,
                active_agent TEXT NOT NULL,
                language TEXT NOT NULL,
                messages TEXT DEFAULT '{}',
                updated_at TIMESTAMP NOT NULL
            )
            """
        )
        # Migration check: ensure 'messages' column exists if db was created earlier
        cursor = conn.execute("PRAGMA table_info(family_sessions)")
        cols = [row[1] for row in cursor.fetchall()]
        if "messages" not in cols:
            conn.execute("ALTER TABLE family_sessions ADD COLUMN messages TEXT DEFAULT '{}'")
        conn.commit()


def generate_session_code() -> str:
    """Generate a secure, random family ID formatted as FAM-XXXXXXXX."""
    return f"FAM-{uuid.uuid4().hex[:8].upper()}"


def save_session(
    session_code: str,
    family_memory: dict,
    progress: dict,
    active_agent: str = "document_guide",
    language: str = "English",
    messages: dict | None = None
) -> str:
    """Save or update full family session state in SQLite database."""
    init_db()

    code = (session_code or "").strip().upper()
    if not code or code == "NEW":
        code = generate_session_code()

    now_str = datetime.now().isoformat()
    mem_json = json.dumps(family_memory or {}, ensure_ascii=False)
    prog_json = json.dumps(progress or {}, ensure_ascii=False)
    msg_json = json.dumps(messages or {}, ensure_ascii=False)

    with get_db_connection() as conn:
        conn.execute(
            """
            INSERT INTO family_sessions (session_code, family_memory, progress, active_agent, language, messages, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(session_code) DO UPDATE SET
                family_memory=excluded.family_memory,
                progress=excluded.progress,
                active_agent=excluded.active_agent,
                language=excluded.language,
                messages=excluded.messages,
                updated_at=excluded.updated_at
            """,
            (code, mem_json, prog_json, active_agent, language, msg_json, now_str)
        )
        conn.commit()

    return code


def load_session(session_code: str) -> dict | None:
    """Load complete session state by session code."""
    init_db()

    code = (session_code or "").strip().upper()
    if not code:
        return None

    with get_db_connection() as conn:
        row = conn.execute(
            "SELECT * FROM family_sessions WHERE session_code = ?",
            (code,)
        ).fetchone()

        if not row:
            return None

        try:
            raw_msg = row["messages"] if "messages" in row.keys() else "{}"
            parsed_msg = json.loads(raw_msg) if raw_msg else {}
            return {
                "session_code": row["session_code"],
                "family_memory": json.loads(row["family_memory"]),
                "progress": json.loads(row["progress"]),
                "active_agent": row["active_agent"],
                "language": row["language"],
                "messages": parsed_msg,
                "updated_at": row["updated_at"]
            }
        except Exception:
            return None
