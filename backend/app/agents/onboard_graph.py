"""Module 3: Onboard & Learn LangGraph Tool-Calling Workflow with Granular HITL Approval."""
from __future__ import annotations

import json
import time
import uuid
from typing import Any, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from app.config import get_settings
from app.core.audit_chain import get_audit_chain
from app.core.llm_adapter import get_llm_adapter
from app.core.pii_redactor import redact_pii
from app.models.schemas import (
    ChecklistTask,
    CourseRecommendation,
    OnboardArtifactsResponse,
    OnboardRequest,
    TrustMetadata,
    UserRole,
)


class OnboardState(TypedDict, total=False):
    run_id: str
    hire_name: str
    role_title: str
    entity: str
    department: str
    start_date: str
    manager_name: str
    redacted_input: str
    pii_redacted_count: int
    pii_entities: list[str]
    plan_30_60_90: dict[str, list[str]]
    recommended_courses: list[dict[str, Any]]
    welcome_email: dict[str, str]
    checklist_tasks: list[dict[str, Any]]
    item_approvals: dict[str, str]
    approval_status: str
    llm_provider: str
    estimated_cost_usd: float


_ONBOARD_RUNS: dict[str, dict[str, Any]] = {}


def load_courses() -> list[dict[str, Any]]:
    settings = get_settings()
    return json.loads(settings.courses_path.read_text(encoding="utf-8"))


# --- LangGraph Tools ---
def tool_generate_30_60_90(hire_name: str, role_title: str, entity: str, department: str, start_date: str) -> tuple[dict[str, list[str]], str, float]:
    role_l = role_title.lower()
    entity_context = {
        "BazaarX": "BazaarX multi-brand marketplace platform & seller checkout flows",
        "LogiFlow": "LogiFlow hyperlocal warehouse dispatch, fleet routing, and SLA pipelines",
        "BrandCraft": "BrandCraft D2C SaaS storefront, merchant analytics, and retention loops",
    }.get(entity, f"{entity} product stack")

    llm = get_llm_adapter()
    if llm.active_provider != "demo":
        resp = llm.complete(
            "Return valid JSON only with keys 'day_30', 'day_60', 'day_90', each mapping to a list of 3 crisp onboarding milestones.",
            f"New hire: {hire_name}, Role: {role_title}, Entity: {entity} ({entity_context}), Department: {department}, Start Date: {start_date}.",
            temperature=0.2,
        )
        if resp.text:
            try:
                cleaned = resp.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                parsed = json.loads(cleaned)
                if all(k in parsed for k in ("day_30", "day_60", "day_90")):
                    return parsed, resp.provider, resp.estimated_cost_usd
            except Exception:
                pass

    if "ai" in role_l or "ml" in role_l or "engineer" in role_l:
        plan = {
            "day_30": [
                f"Complete CyberHub HQ onboarding, Okta MFA + WireGuard VPN setup, and shadow {entity_context} architecture sessions.",
                f"Ship first production PR in {entity} repository with automated pytest & PII-redaction safety checks.",
                "Complete mandatory POSH, DPDP Act 2023, and GenAI Acceptable Use certifications.",
            ],
            "day_60": [
                f"Own end-to-end design review for an {role_title} initiative impacting {entity} reliability or AI latency.",
                "Establish golden evaluation benchmarks and observability dashboards with the Data & AI Guild.",
                "Lead cross-functional sprint demo with Product and People Ops stakeholders.",
            ],
            "day_90": [
                f"Deliver measurable production impact KPI on {entity_context} and mentor incoming cohort peers.",
                "Complete Day-90 probation milestone check-in with reporting manager and HRBP.",
                "Publish internal engineering RFC or tech-talk sharing lessons across BazaarX, LogiFlow, and BrandCraft.",
            ],
        }
    elif "growth" in role_l or "analyst" in role_l or "product" in role_l:
        plan = {
            "day_30": [
                f"Master {entity_context} metrics tree, DuckDB warehouse schema, and weekly business review cadence.",
                "Shadow 5 merchant/customer calls and audit existing acquisition & retention funnel dashboards.",
                "Complete mandatory POSH, DPDP privacy, and Kaveri Digital Way induction modules.",
            ],
            "day_60": [
                f"Design and launch 2 statistically powered A/B experiments or lifecycle campaigns for {entity}.",
                "Present cohort diagnostic memo identifying top activation friction and LTV upside.",
                "Align Q2 OKR roadmap with Engineering, Design, and Growth Leadership.",
            ],
            "day_90": [
                f"Own primary KPI target for {entity} merchant activation/retention and establish self-serve reporting.",
                "Complete Day-90 probation milestone review and document reusable playbooks.",
                "Co-lead cross-entity growth sync across BazaarX and BrandCraft.",
            ],
        }
    else:
        plan = {
            "day_30": [
                f"Complete Kaveri Digital Group induction, IT setup, and stakeholder 1:1s across {entity}.",
                f"Shadow core {department} workflows and document key SOPs & SLA baselines.",
                "Finish mandatory POSH and DPDP InfoSec compliance modules within first 14 days.",
            ],
            "day_60": [
                f"Take full ownership of core {role_title} deliverables and weekly KPI reviews for {entity}.",
                "Identify and implement one automation or process improvement saving team cycle time.",
                "Conduct mid-probation calibration check-in with reporting manager.",
            ],
            "day_90": [
                f"Deliver Q1 goals independently and present 90-day impact readout to {department} leadership.",
                "Complete Day-90 probation review and finalize personal L&D budget utilization plan (₹18,000 stipend).",
                "Participate in cross-entity peer review across Gurugram HQ hubs.",
            ],
        }
    return plan, "tool-calling-planner", 0.0


def tool_pick_courses(role_title: str, department: str) -> list[dict[str, Any]]:
    courses = load_courses()
    role_tokens = set(role_title.lower().split()) | set(department.lower().split())
    picked: list[dict[str, Any]] = []

    for c in courses:
        c_roles_l = " ".join(c["roles"]).lower()
        if c["mandatory"] or "all" in c_roles_l:
            picked.append({
                **c,
                "reason": "Mandatory Day-14 compliance & Kaveri Digital Group induction requirement.",
            })
            continue

        score = sum(1 for tok in role_tokens if len(tok) > 2 and (tok in c_roles_l or tok in c["title"].lower() or tok in c["category"].lower()))
        if score > 0:
            picked.append({
                **c,
                "reason": f"Tailored for {role_title} ({department}) skill ramp-up by Day {c['day_target']}.",
                "_score": score,
            })

    mandatory = [p for p in picked if p["mandatory"]]
    electives = sorted([p for p in picked if not p["mandatory"]], key=lambda x: (-x.get("_score", 0), x["day_target"]))[:4]
    final = mandatory + electives
    for item in final:
        item.pop("_score", None)
    return final


def tool_draft_welcome_email(hire_name: str, role_title: str, entity: str, start_date: str, manager_name: str) -> dict[str, str]:
    subject = f"Welcome to Kaveri Digital Group ({entity}), {hire_name}! Your Day-1 Guide for {start_date}"
    body = (
        f"Hi {hire_name},\n\n"
        f"We are thrilled to welcome you to {entity} at Kaveri Digital Group as our new {role_title}, starting {start_date}!\n\n"
        f"Day-1 Reporting Details (Gurugram HQ):\n"
        f"• Location: DLF CyberHub, Tower B, 7th Floor, Gurugram (10:00 AM IST)\n"
        f"• Reporting Manager: {manager_name}\n"
        f"• Onboarding Buddy: Assigned in your checklist below for coffee & codebase/domain walkthrough\n"
        f"• IT & Access: Your corporate laptop and CyberHub RFID pass are staged for HR approval and will be handed over at reception.\n\n"
        f"Please keep your Aadhaar/PAN handy only for official HRMS verification (never share credentials over chat). "
        f"Looking forward to building together!\n\n"
        f"Warm regards,\nPeople Operations — Kaveri Digital Group"
    )
    return {"to": f"{hire_name.lower().replace(' ', '.')}@kaveridigital.in", "subject": subject, "body": body}


def tool_stage_tasks(hire_name: str, role_title: str, entity: str) -> list[dict[str, Any]]:
    is_tech = any(k in role_title.lower() for k in ("engineer", "ai", "ml", "product", "data"))
    laptop_spec = "MacBook Pro M3 (16GB/512GB) + YubiKey" if is_tech else "Lenovo ThinkPad X1 + YubiKey"
    return [
        {
            "task_id": "TSK-IT-01",
            "title": f"Provision {laptop_spec} & Okta SSO / WireGuard VPN for {hire_name}",
            "owner_team": "IT Infrastructure",
            "due_day": -2,
            "category": "IT Provisioning",
            "status": "pending_approval",
        },
        {
            "task_id": "TSK-SEC-02",
            "title": f"Issue Gurugram CyberHub Tower B Day-1 Access Pass ({entity})",
            "owner_team": "Workplace & Facilities",
            "due_day": 1,
            "category": "Office Access",
            "status": "pending_approval",
        },
        {
            "task_id": "TSK-CMP-03",
            "title": "Enroll in Mandatory POSH Act & DPDP Security Certification (Due Day 14)",
            "owner_team": "People Compliance",
            "due_day": 14,
            "category": "Compliance",
            "status": "pending_approval",
        },
        {
            "task_id": "TSK-BUD-04",
            "title": f"Match Onboarding Buddy from {entity} {role_title} Guild & schedule Day-1 lunch",
            "owner_team": "People Experience",
            "due_day": 1,
            "category": "Buddy Program",
            "status": "pending_approval",
        },
    ]


# --- LangGraph Nodes ---
def _onboard_redact_node(state: OnboardState) -> OnboardState:
    raw = f"{state['hire_name']} | {state['role_title']} | {state['entity']} | {state['start_date']}"
    res = redact_pii(raw)
    return {
        "redacted_input": res.redacted_text,
        "pii_redacted_count": res.pii_redacted_count,
        "pii_entities": res.pii_entities,
    }


def _onboard_plan_node(state: OnboardState) -> OnboardState:
    plan, provider, cost = tool_generate_30_60_90(
        state["hire_name"],
        state["role_title"],
        state["entity"],
        state["department"],
        state["start_date"],
    )
    return {"plan_30_60_90": plan, "llm_provider": provider, "estimated_cost_usd": cost}


def _onboard_courses_node(state: OnboardState) -> OnboardState:
    courses = tool_pick_courses(state["role_title"], state["department"])
    return {"recommended_courses": courses}


def _onboard_email_tasks_node(state: OnboardState) -> OnboardState:
    email = tool_draft_welcome_email(
        state["hire_name"],
        state["role_title"],
        state["entity"],
        state["start_date"],
        state["manager_name"],
    )
    tasks = tool_stage_tasks(state["hire_name"], state["role_title"], state["entity"])
    return {
        "welcome_email": email,
        "checklist_tasks": tasks,
        "item_approvals": {
            "plan": "pending_approval",
            "courses": "pending_approval",
            "email": "pending_approval",
            "tasks": "pending_approval",
        },
        "approval_status": "pending_approval",
    }


def _dispatch_onboarding_node(state: OnboardState) -> OnboardState:
    # Executed only after explicit HR Admin approval resumes LangGraph interrupt
    return {}


def _build_onboard_graph():
    builder = StateGraph(OnboardState)
    builder.add_node("redact", _onboard_redact_node)
    builder.add_node("plan_30_60_90", _onboard_plan_node)
    builder.add_node("pick_courses", _onboard_courses_node)
    builder.add_node("draft_email_and_tasks", _onboard_email_tasks_node)
    builder.add_node("dispatch_onboarding", _dispatch_onboarding_node)

    builder.set_entry_point("redact")
    builder.add_edge("redact", "plan_30_60_90")
    builder.add_edge("plan_30_60_90", "pick_courses")
    builder.add_edge("pick_courses", "draft_email_and_tasks")
    builder.add_edge("draft_email_and_tasks", "dispatch_onboarding")
    builder.add_edge("dispatch_onboarding", END)
    return builder.compile(checkpointer=MemorySaver(), interrupt_before=["dispatch_onboarding"])


_onboard_graph = _build_onboard_graph()


def run_onboarding_workflow(req: OnboardRequest, role: UserRole) -> OnboardArtifactsResponse:
    t0 = time.perf_counter()
    run_id = f"ONB-{uuid.uuid4().hex[:6].upper()}"
    config = {"configurable": {"thread_id": run_id}}

    _onboard_graph.invoke(
        {
            "run_id": run_id,
            "hire_name": req.hire_name,
            "role_title": req.role_title,
            "entity": req.entity,
            "department": req.department,
            "start_date": req.start_date,
            "manager_name": req.manager_name,
        },
        config=config,
    )
    state = _onboard_graph.get_state(config).values
    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    audit_id, chain_hash = get_audit_chain().log_event(
        module="onboard",
        action="generate_onboarding_bundle",
        role=role.value,
        redacted_input=state["redacted_input"],
        pii_redacted_count=state["pii_redacted_count"],
        pii_entities=state["pii_entities"],
        tool_calls=[
            "tool_generate_30_60_90",
            "tool_pick_courses",
            "tool_draft_welcome_email",
            "tool_stage_tasks",
            "langgraph_hitl_approval_interrupt",
        ],
        approval_status="pending_approval",
        latency_ms=latency_ms,
        estimated_cost_usd=state.get("estimated_cost_usd", 0.0),
    )

    resp = OnboardArtifactsResponse(
        run_id=run_id,
        hire_name=req.hire_name,
        role_title=req.role_title,
        entity=req.entity,
        department=req.department,
        start_date=req.start_date,
        plan_30_60_90=state["plan_30_60_90"],
        recommended_courses=[CourseRecommendation(**c) for c in state["recommended_courses"]],
        welcome_email=state["welcome_email"],
        checklist_tasks=[ChecklistTask(**t) for t in state["checklist_tasks"]],
        approval_status="pending_approval",
        item_approvals=state["item_approvals"],  # type: ignore[arg-type]
        trust=TrustMetadata(
            pii_redacted_count=state["pii_redacted_count"],
            pii_entities=state["pii_entities"],
            redacted_input=state["redacted_input"],
            role=role,
            approval_status="pending_approval",
            audit_id=audit_id,
            chain_hash=chain_hash,
            llm_provider=state.get("llm_provider", "tool-calling-planner"),
            latency_ms=latency_ms,
            estimated_cost_usd=state.get("estimated_cost_usd", 0.0),
        ),
    )
    _ONBOARD_RUNS[run_id] = resp.model_dump()
    return resp


def approve_onboarding_run(
    run_id: str,
    decision: str,
    role: UserRole,
    item_key: str | None = "all",
    reviewer_note: str | None = None,
) -> OnboardArtifactsResponse:
    t0 = time.perf_counter()
    if run_id not in _ONBOARD_RUNS:
        raise ValueError(f"Onboarding run {run_id} not found")

    stored = _ONBOARD_RUNS[run_id]
    key = (item_key or "all").lower()
    approvals = dict(stored["item_approvals"])

    if key == "all":
        for k in approvals:
            approvals[k] = decision
        for t in stored["checklist_tasks"]:
            t["status"] = decision
    elif key in approvals:
        approvals[key] = decision
        if key == "tasks":
            for t in stored["checklist_tasks"]:
                t["status"] = decision
    else:
        raise ValueError(f"Invalid item_key '{key}'. Expected one of plan, courses, email, tasks, all.")

    # Compute overall status
    vals = set(approvals.values())
    if vals == {"approved"}:
        overall = "approved"
    elif "rejected" in vals and "pending_approval" not in vals and "approved" not in vals:
        overall = "rejected"
    elif "pending_approval" in vals:
        overall = "pending_approval"
    else:
        overall = "approved" if "approved" in vals else "rejected"

    if overall != "pending_approval":
        config = {"configurable": {"thread_id": run_id}}
        try:
            snap = _onboard_graph.get_state(config)
            if snap and snap.next:
                _onboard_graph.update_state(config, {"approval_status": overall, "item_approvals": approvals})
                _onboard_graph.invoke(None, config=config)
        except Exception:
            pass

    latency_ms = round((time.perf_counter() - t0) * 1000, 2)
    audit_id, chain_hash = get_audit_chain().log_event(
        module="onboard",
        action=f"onboard_{key}_{decision}",
        role=role.value,
        redacted_input=f"Onboarding '{key}' {decision} for {stored['hire_name']} ({run_id})",
        tool_calls=["langgraph_hitl_resume"] if overall != "pending_approval" else ["langgraph_hitl_partial_update"],
        approval_status=overall,
        latency_ms=latency_ms,
    )

    stored["item_approvals"] = approvals
    stored["approval_status"] = overall
    stored["trust"]["approval_status"] = overall
    stored["trust"]["role"] = role.value
    stored["trust"]["audit_id"] = audit_id
    stored["trust"]["chain_hash"] = chain_hash
    stored["trust"]["latency_ms"] = latency_ms
    return OnboardArtifactsResponse(**stored)
