"""Tests for Telegram Bot Webhook Adapter and Audit Verification API."""
from __future__ import annotations


def test_telegram_webhook_wired_to_ask_hr(client):
    payload = {
        "update_id": 9901,
        "message": {
            "message_id": 42,
            "chat": {"id": 551234, "type": "private"},
            "from": {"id": 1001, "username": "ananya_kdg", "first_name": "Ananya"},
            "text": "My PAN is ABCDE1234F — what is the referral bonus for L4?",
        },
    }
    resp = client.post("/api/telegram/webhook", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["ok"] is True
    assert data["channel"] == "telegram"
    assert "60,000" in data["reply_text"]
    assert "Privacy Guard: 1 PII field(s) redacted" in data["reply_text"]
    assert data["ask_hr_response"]["trust"]["pii_redacted_count"] == 1


def test_audit_endpoint_and_verify(client):
    entries = client.get("/api/audit?limit=20", headers={"X-User-Role": "HR Admin"})
    assert entries.status_code == 200
    assert len(entries.json()) >= 1

    verify = client.get("/api/audit/verify", headers={"X-User-Role": "HR Admin"})
    assert verify.status_code == 200
    assert verify.json()["valid"] is True
