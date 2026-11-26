import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("DATABASE_PATH", str(BASE_DIR / "ai_interview_bot.db")))


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def db_session():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with db_session() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS attempts (
                id TEXT PRIMARY KEY,
                domain TEXT NOT NULL,
                resume_filename TEXT,
                resume_text TEXT,
                resume_score REAL,
                resume_eligible INTEGER DEFAULT 0,
                resume_feedback_json TEXT,

                aptitude_questions_json TEXT,
                aptitude_answers_json TEXT,
                aptitude_started_at TEXT,
                aptitude_submitted_at TEXT,
                aptitude_score REAL,
                aptitude_passed INTEGER,
                aptitude_feedback_json TEXT,

                coding_questions_json TEXT,
                coding_submissions_json TEXT,
                coding_score REAL,
                coding_passed INTEGER,
                coding_feedback_json TEXT,

                hr_messages_json TEXT,
                hr_evaluations_json TEXT,
                hr_score REAL,
                hr_passed INTEGER,
                hr_feedback_json TEXT,

                current_stage TEXT NOT NULL DEFAULT 'RESUME',
                status TEXT NOT NULL DEFAULT 'IN_PROGRESS',
                final_result TEXT,
                overall_score REAL,
                termination_reason TEXT,
                violation_count INTEGER NOT NULL DEFAULT 0,
                admin_authorized_resume INTEGER NOT NULL DEFAULT 0,

                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS violations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                attempt_id TEXT NOT NULL,
                violation_type TEXT NOT NULL,
                stage TEXT NOT NULL,
                details TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (attempt_id) REFERENCES attempts(id)
            );
            """
        )


def serialize_json(data) -> str:
    return json.dumps(data, ensure_ascii=False)


def deserialize_json(raw: str | None, default=None):
    if not raw:
        return default
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return default
