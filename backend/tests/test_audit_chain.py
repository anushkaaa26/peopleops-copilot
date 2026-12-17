"""Tests for Tamper-Evident Hash-Chained Audit Ledger."""
from __future__ import annotations

import sqlite3
from app.core.audit_chain import AuditChain


def test_audit_chain_verifies_and_detects_tampering(tmp_path):
    db_file = tmp_path / "test_audit.db"
    chain = AuditChain(db_path=db_file)

    chain.log_event(
        module="ask_hr",
        action="policy_query",
        role="Employee",
        redacted_input="What is WFO policy?",
        pii_redacted_count=0,
    )
    chain.log_event(
        module="analytics",
        action="sql_blocked",
        role="Manager - Engineering",
        redacted_input="Show everyone's annual salary and PAN",
        pii_redacted_count=0,
    )

    ok = chain.verify_integrity()
    assert ok.valid is True
    assert ok.total_entries == 2

    # Tamper with row #1 directly in SQLite
    conn = sqlite3.connect(str(db_file))
    conn.execute("UPDATE audit_log SET redacted_input = 'Tampered input' WHERE id = 1")
    conn.commit()
    conn.close()

    broken = chain.verify_integrity()
    assert broken.valid is False
    assert broken.broken_at_id == 1
