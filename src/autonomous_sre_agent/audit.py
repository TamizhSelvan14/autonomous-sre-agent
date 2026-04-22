import json
import sqlite3
from datetime import datetime, timezone
from typing import List, Dict, Any


class AuditStore:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.initialize()

    def initialize(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS triage_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    incident_title TEXT NOT NULL,
                    service TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    status TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    payload TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS approvals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    triage_run_id INTEGER NOT NULL,
                    actor TEXT NOT NULL,
                    decision TEXT NOT NULL,
                    notes TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(triage_run_id) REFERENCES triage_runs(id)
                )
                """
            )
            conn.commit()

    def save_run(self, payload: Dict[str, Any]) -> int:
        now = datetime.now(timezone.utc).isoformat()
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                """
                INSERT INTO triage_runs(created_at, incident_title, service, severity, status, confidence, payload)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    now,
                    payload["incident_title"],
                    payload["service"],
                    payload["severity"],
                    "PENDING",
                    payload["confidence"],
                    json.dumps(payload),
                ),
            )
            conn.commit()
            return int(cur.lastrowid)

    def record_approval(self, run_id: int, actor: str, decision: str, notes: str):
        now = datetime.now(timezone.utc).isoformat()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO approvals(triage_run_id, actor, decision, notes, created_at) VALUES (?, ?, ?, ?, ?)",
                (run_id, actor, decision, notes, now),
            )
            conn.execute(
                "UPDATE triage_runs SET status = ? WHERE id = ?",
                (decision.upper(), run_id),
            )
            conn.commit()

    def list_runs(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT id, created_at, incident_title, service, severity, status, confidence FROM triage_runs ORDER BY id DESC"
            ).fetchall()
            return [dict(row) for row in rows]
