"""Tamper-evident SHA-256 hash-chained audit ledger."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.config import get_settings
from app.models.schemas import AuditEntry, AuditVerifyResponse

GENESIS_HASH = "0" * 64
_DB_LOCK = threading.Lock()


class AuditChain:
    """Append-only SQLite ledger where each row commits to the previous SHA-256 hash."""

    def __init__(self, db_path: Path | None = None) -> None:
        settings = get_settings()
        self.db_path = db_path or settings.audit_db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with _DB_LOCK:
            conn = self._connect()
            try:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS audit_log (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        audit_id TEXT NOT NULL UNIQUE,
                        timestamp TEXT NOT NULL,
                        module TEXT NOT NULL,
                        action TEXT NOT NULL,
                        role TEXT NOT NULL,
                        redacted_input TEXT NOT NULL,
                        pii_redacted_count INTEGER NOT NULL,
                        pii_entities TEXT NOT NULL,
                        tool_calls TEXT NOT NULL,
                        approval_status TEXT NOT NULL,
                        latency_ms REAL NOT NULL,
                        estimated_cost_usd REAL NOT NULL,
                        prev_hash TEXT NOT NULL,
                        entry_hash TEXT NOT NULL
                    )
                """)
                conn.commit()
            finally:
                conn.close()

    @staticmethod
    def _compute_hash(payload: dict) -> str:
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def log_event(
        self,
        *,
        module: str,
        action: str,
        role: str,
        redacted_input: str,
        pii_redacted_count: int = 0,
        pii_entities: list[str] | None = None,
        tool_calls: list[str] | None = None,
        approval_status: str = "not_required",
        latency_ms: float = 0.0,
        estimated_cost_usd: float = 0.0,
    ) -> tuple[str, str]:
        audit_id = f"AUD-{uuid.uuid4().hex[:10].upper()}"
        timestamp = datetime.now(timezone.utc).isoformat()
        entities = pii_entities or []
        tools = tool_calls or []

        with _DB_LOCK:
            conn = self._connect()
            try:
                row = conn.execute(
                    "SELECT entry_hash FROM audit_log ORDER BY id DESC LIMIT 1"
                ).fetchone()
                prev_hash = row["entry_hash"] if row else GENESIS_HASH

                hash_payload = {
                    "audit_id": audit_id,
                    "timestamp": timestamp,
                    "module": module,
                    "action": action,
                    "role": role,
                    "redacted_input": redacted_input,
                    "pii_redacted_count": int(pii_redacted_count),
                    "pii_entities": entities,
                    "tool_calls": tools,
                    "approval_status": approval_status,
                    "latency_ms": round(float(latency_ms), 3),
                    "estimated_cost_usd": round(float(estimated_cost_usd), 6),
                    "prev_hash": prev_hash,
                }
                entry_hash = self._compute_hash(hash_payload)

                conn.execute(
                    """
                    INSERT INTO audit_log (
                        audit_id, timestamp, module, action, role,
                        redacted_input, pii_redacted_count, pii_entities,
                        tool_calls, approval_status, latency_ms, estimated_cost_usd,
                        prev_hash, entry_hash
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        audit_id,
                        timestamp,
                        module,
                        action,
                        role,
                        redacted_input,
                        int(pii_redacted_count),
                        json.dumps(entities),
                        json.dumps(tools),
                        approval_status,
                        round(float(latency_ms), 3),
                        round(float(estimated_cost_usd), 6),
                        prev_hash,
                        entry_hash,
                    ),
                )
                conn.commit()
                return audit_id, entry_hash
            finally:
                conn.close()

    def list_entries(self, limit: int = 100, module: str | None = None) -> list[AuditEntry]:
        with _DB_LOCK:
            conn = self._connect()
            try:
                if module:
                    rows = conn.execute(
                        "SELECT * FROM audit_log WHERE module = ? ORDER BY id DESC LIMIT ?",
                        (module, limit),
                    ).fetchall()
                else:
                    rows = conn.execute(
                        "SELECT * FROM audit_log ORDER BY id DESC LIMIT ?",
                        (limit,),
                    ).fetchall()
                return [
                    AuditEntry(
                        id=r["id"],
                        audit_id=r["audit_id"],
                        timestamp=r["timestamp"],
                        module=r["module"],
                        action=r["action"],
                        role=r["role"],
                        redacted_input=r["redacted_input"],
                        pii_redacted_count=r["pii_redacted_count"],
                        pii_entities=json.loads(r["pii_entities"]),
                        tool_calls=json.loads(r["tool_calls"]),
                        approval_status=r["approval_status"],
                        latency_ms=r["latency_ms"],
                        estimated_cost_usd=r["estimated_cost_usd"],
                        prev_hash=r["prev_hash"],
                        entry_hash=r["entry_hash"],
                    )
                    for r in rows
                ]
            finally:
                conn.close()

    def verify_integrity(self) -> AuditVerifyResponse:
        with _DB_LOCK:
            conn = self._connect()
            try:
                rows = conn.execute("SELECT * FROM audit_log ORDER BY id ASC").fetchall()
                if not rows:
                    return AuditVerifyResponse(
                        valid=True,
                        total_entries=0,
                        broken_at_id=None,
                        latest_hash=GENESIS_HASH,
                        message="Audit ledger initialized (0 entries); genesis chain intact.",
                    )

                expected_prev = GENESIS_HASH
                latest_hash = GENESIS_HASH
                for r in rows:
                    if r["prev_hash"] != expected_prev:
                        return AuditVerifyResponse(
                            valid=False,
                            total_entries=len(rows),
                            broken_at_id=r["id"],
                            latest_hash=r["entry_hash"],
                            message=f"Hash chain link mismatch at row #{r['id']} ({r['audit_id']}).",
                        )

                    hash_payload = {
                        "audit_id": r["audit_id"],
                        "timestamp": r["timestamp"],
                        "module": r["module"],
                        "action": r["action"],
                        "role": r["role"],
                        "redacted_input": r["redacted_input"],
                        "pii_redacted_count": int(r["pii_redacted_count"]),
                        "pii_entities": json.loads(r["pii_entities"]),
                        "tool_calls": json.loads(r["tool_calls"]),
                        "approval_status": r["approval_status"],
                        "latency_ms": round(float(r["latency_ms"]), 3),
                        "estimated_cost_usd": round(float(r["estimated_cost_usd"]), 6),
                        "prev_hash": r["prev_hash"],
                    }
                    recomputed = self._compute_hash(hash_payload)
                    if recomputed != r["entry_hash"]:
                        return AuditVerifyResponse(
                            valid=False,
                            total_entries=len(rows),
                            broken_at_id=r["id"],
                            latest_hash=r["entry_hash"],
                            message=f"Tampering detected: SHA-256 checksum failed at row #{r['id']} ({r['audit_id']}).",
                        )
                    expected_prev = r["entry_hash"]
                    latest_hash = r["entry_hash"]

                return AuditVerifyResponse(
                    valid=True,
                    total_entries=len(rows),
                    broken_at_id=None,
                    latest_hash=latest_hash,
                    message=f"All {len(rows)} audit records verified. SHA-256 hash chain is unbroken.",
                )
            finally:
                conn.close()


_audit_chain: AuditChain | None = None


def get_audit_chain() -> AuditChain:
    global _audit_chain
    if _audit_chain is None:
        _audit_chain = AuditChain()
    return _audit_chain
