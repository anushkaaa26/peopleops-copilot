"""Tests for Module 2 (Hire) & Module 3 (Onboard & Learn) including RBAC & HITL."""
from __future__ import annotations


def test_hire_rbac_and_blind_screening_and_bias_audit(client):
    # Employee blocked from screening resumes
    denied = client.post("/api/hire/screen", json={"jd_id": "jd_ai_eng"}, headers={"X-User-Role": "Employee"})
    assert denied.status_code == 403

    # Manager - Engineering can screen in Blind Mode
    res = client.post(
        "/api/hire/screen",
        json={"jd_id": "jd_ai_eng", "blind_mode": True},
        headers={"X-User-Role": "Manager - Engineering"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["approval_status"] == "pending_approval"
    assert len(data["shortlist"]) == 8
    assert data["shortlist"][0]["display_name"].startswith("CAND-BLIND-")
    assert len(data["shortlist"][0]["interview_questions"]) == 3
    assert data["trust"]["pii_redacted_count"] > 0

    # Approve shortlist
    app_res = client.post(
        f"/api/hire/runs/{data['run_id']}/approve",
        json={"decision": "approved"},
        headers={"X-User-Role": "HR Admin"},
    )
    assert app_res.status_code == 200
    assert app_res.json()["approval_status"] == "approved"

    # Bias Audit in Blind Mode -> 100% rank stability
    bias = client.post(
        "/api/hire/bias-audit",
        json={"jd_id": "jd_ai_eng", "blind_mode": True},
        headers={"X-User-Role": "HR Admin"},
    )
    assert bias.status_code == 200
    bdata = bias.json()
    assert bdata["rank_stability_pct"] == 100.0
    assert bdata["max_rank_delta"] == 0


def test_onboard_workflow_and_hitl_approval(client):
    # Course catalog accessible to Employee
    courses = client.get("/api/onboard/courses", headers={"X-User-Role": "Employee"})
    assert courses.status_code == 200
    assert len(courses.json()) == 15

    # Generating onboarding blocked for Employee
    denied = client.post(
        "/api/onboard/generate",
        json={"hire_name": "Ishaan Verma", "role_title": "AI Engineer", "entity": "BazaarX", "start_date": "2027-01-10"},
        headers={"X-User-Role": "Employee"},
    )
    assert denied.status_code == 403

    # Manager can generate onboarding bundle -> starts Pending Approval
    gen = client.post(
        "/api/onboard/generate",
        json={"hire_name": "Ishaan Verma", "role_title": "AI Engineer", "entity": "BazaarX", "start_date": "2027-01-10"},
        headers={"X-User-Role": "Manager - Engineering"},
    )
    assert gen.status_code == 200
    gdata = gen.json()
    assert gdata["approval_status"] == "pending_approval"
    assert len(gdata["checklist_tasks"]) == 4
    assert all(t["status"] == "pending_approval" for t in gdata["checklist_tasks"])

    # Manager cannot give final HR approval; HR Admin can
    mgr_denied = client.post(
        f"/api/onboard/runs/{gdata['run_id']}/approve",
        json={"decision": "approved", "item_key": "all"},
        headers={"X-User-Role": "Manager - Engineering"},
    )
    assert mgr_denied.status_code == 403

    hr_ok = client.post(
        f"/api/onboard/runs/{gdata['run_id']}/approve",
        json={"decision": "approved", "item_key": "all"},
        headers={"X-User-Role": "HR Admin"},
    )
    assert hr_ok.status_code == 200
    assert hr_ok.json()["approval_status"] == "approved"
    assert all(t["status"] == "approved" for t in hr_ok.json()["checklist_tasks"])
