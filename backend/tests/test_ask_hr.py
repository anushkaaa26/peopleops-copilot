"""Tests for Module 1: Ask HR, Grounding Refusal, HITL Ticket, and Live Policy Update."""
from __future__ import annotations


def test_ask_hr_in_scope_returns_citation(client):
    resp = client.post(
        "/api/ask-hr",
        json={"question": "How many days of Casual Leave do employees get?"},
        headers={"X-User-Role": "Employee"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["grounded"] is True
    assert len(data["citations"]) >= 1
    assert any("Leave Policy" in c["citation_tag"] for c in data["citations"])
    assert "12" in data["answer"]


def test_ask_hr_out_of_scope_trap_refuses_cleanly(client):
    resp = client.post(
        "/api/ask-hr",
        json={"question": "Can I bring my pet dog to the Gurugram office?"},
        headers={"X-User-Role": "Employee"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["grounded"] is False
    assert data["citations"] == []


def test_ask_hr_escalate_and_rbac_ticket_approval(client):
    esc = client.post(
        "/api/ask-hr/escalate",
        json={"question": "Can I bring my pet dog to the Gurugram office?"},
        headers={"X-User-Role": "Employee"},
    )
    assert esc.status_code == 200
    ticket = esc.json()["ticket"]
    assert ticket["status"] == "pending_approval"

    # Employee cannot approve HR tickets
    denied = client.post(
        f"/api/ask-hr/tickets/{ticket['ticket_id']}/approve",
        json={"decision": "approved"},
        headers={"X-User-Role": "Employee"},
    )
    assert denied.status_code == 403

    # HR Admin can approve
    approved = client.post(
        f"/api/ask-hr/tickets/{ticket['ticket_id']}/approve",
        json={"decision": "approved", "reviewer_note": "Pets are not allowed in CyberHub Tower B."},
        headers={"X-User-Role": "HR Admin"},
    )
    assert approved.status_code == 200
    assert approved.json()["ticket"]["status"] == "approved"


def test_simulate_policy_update_live_reindex(client):
    # Employee blocked from policy edits
    denied = client.post(
        "/api/policies/simulate-update",
        json={"filename": "leave_and_attendance.md", "section_heading": "## §3.2 Test", "section_body": "Test"},
        headers={"X-User-Role": "Employee"},
    )
    assert denied.status_code == 403

    # HR Admin updates policy and live reindexes
    ok = client.post(
        "/api/policies/simulate-update",
        json={
            "filename": "leave_and_attendance.md",
            "section_heading": "## §3.2 Monsoon & Air-Quality Emergency WFH",
            "section_body": "During severe AQI (>400) in Gurugram, employees may work remotely for up to 5 consecutive days.",
        },
        headers={"X-User-Role": "HR Admin"},
    )
    assert ok.status_code == 200
    assert ok.json()["status"] == "reindexed"

    # Query newly indexed policy immediately
    q = client.post(
        "/api/ask-hr",
        json={"question": "Can I work remotely during severe AQI or monsoon advisories in Gurugram?"},
        headers={"X-User-Role": "Employee"},
    )
    assert q.status_code == 200
    assert q.json()["grounded"] is True
    assert "400" in q.json()["answer"] or "monsoon" in q.json()["answer"].lower()

    # Reset policies back to clean baseline
    reset = client.post("/api/policies/reset", headers={"X-User-Role": "HR Admin"})
    assert reset.status_code == 200
