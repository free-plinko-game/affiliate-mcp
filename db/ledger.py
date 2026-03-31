import os
import sqlite3
from datetime import datetime, timezone

DATABASE_PATH = os.getenv("DATABASE_PATH", "./ledger.db")


def _get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS ledger (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            pipeline_run_id TEXT,
            agent TEXT NOT NULL,
            action TEXT NOT NULL,
            input_summary TEXT,
            output_summary TEXT,
            target_url TEXT,
            target_kw TEXT,
            status TEXT NOT NULL DEFAULT 'completed'
        )
    """)
    conn.commit()
    return conn


def log_entry(
    agent: str,
    action: str,
    status: str = "completed",
    pipeline_run_id: str | None = None,
    input_summary: str | None = None,
    output_summary: str | None = None,
    target_url: str | None = None,
    target_kw: str | None = None,
) -> dict:
    db = _get_db()
    try:
        now = datetime.now(timezone.utc).isoformat()
        cursor = db.execute(
            """
            INSERT INTO ledger
                (timestamp, pipeline_run_id, agent, action,
                 input_summary, output_summary, target_url, target_kw, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                now,
                pipeline_run_id,
                agent,
                action,
                input_summary,
                output_summary,
                target_url,
                target_kw,
                status,
            ),
        )
        db.commit()
        return {"id": cursor.lastrowid, "timestamp": now}
    finally:
        db.close()


def get_recent(limit: int = 20) -> list[dict]:
    db = _get_db()
    try:
        rows = db.execute(
            "SELECT * FROM ledger ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        db.close()
