"""Shared Pydantic data models for PeopleOps Copilot."""
from __future__ import annotations

from enum import Enum
from typing import Any, Literal
from pydantic import BaseModel, Field


class UserRole(str, Enum):
    EMPLOYEE = "Employee"
    MANAGER_ENG = "Manager - Engineering"
    HR_ADMIN = "HR Admin"


class TrustMetadata(BaseModel):
    pii_redacted_count: int = 0
    pii_entities: list[str] = Field(default_factory=list)
    redacted_input: str = ""
    role: UserRole = UserRole.EMPLOYEE
    approval_status: Literal["not_required", "pending_approval", "approved", "rejected"] = "not_required"
    audit_id: str = ""
    chain_hash: str = ""
    llm_provider: str = "demo"
    latency_ms: float = 0.0
    estimated_cost_usd: float = 0.0


# --- Module 1: Ask HR ---
class AskHRRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=2000)
    channel: str = "web"


class PolicyCitation(BaseModel):
    policy_id: str
    policy_title: str
    section: str
    citation_tag: str
    score: float
    snippet: str


class HRTicket(BaseModel):
    ticket_id: str
    question: str
    redacted_question: str
    role: str
    status: Literal["pending_approval", "approved", "rejected"] = "pending_approval"
    created_at: str
    category: str = "Policy Escalation"
    notes: str | None = None


class AskHRResponse(BaseModel):
    answer: str
    grounded: bool
    refusal_reason: str | None = None
    confidence: float
    citations: list[PolicyCitation] = Field(default_factory=list)
    pending_ticket: HRTicket | None = None
    trust: TrustMetadata


class EscalateTicketRequest(BaseModel):
    question: str
    category: str = "HR Policy Clarification"
    notes: str | None = None


class SimulatePolicyUpdateRequest(BaseModel):
    filename: str = "leave_and_attendance.md"
    section_heading: str = "## §3.2 Monsoon & Air-Quality Emergency WFH"
    section_body: str = (
        "During severe AQI (>400) or red-alert monsoon advisories in Delhi NCR / Gurugram, "
        "employees may work remotely for up to 5 consecutive days without consuming WFA quota, "
        "upon notification to their reporting manager on Slack."
    )


class PolicyDocSummary(BaseModel):
    filename: str
    policy_id: str
    title: str
    citation_label: str
    owner: str
    effective_date: str
    chunk_count: int
    content: str


# --- Module 2: Hire ---
class JDInput(BaseModel):
    jd_id: str = "custom_jd"
    title: str
    entity: str = "BazaarX"
    department: str = "Data & AI"
    location: str = "Gurugram HQ (Hybrid)"
    required_skills: list[str]
    preferred_skills: list[str] = Field(default_factory=list)
    min_experience_years: float = 2.0
    summary: str = ""


class ScreenRequest(BaseModel):
    jd_id: str | None = "jd_ai_eng"
    custom_jd: JDInput | None = None
    blind_mode: bool = True
    candidate_ids: list[str] | None = None


class CandidateScore(BaseModel):
    candidate_id: str
    display_name: str
    blind_token: str
    overall_score: float
    criterion_scores: dict[str, float]
    matched_skills: list[str]
    missing_gaps: list[str]
    interview_questions: list[str]
    stripped_attributes: list[str] = Field(default_factory=list)
    rank: int
    rationale: str


class ScreenRunResponse(BaseModel):
    run_id: str
    jd_title: str
    blind_mode: bool
    approval_status: Literal["pending_approval", "approved", "rejected"]
    shortlist: list[CandidateScore]
    trust: TrustMetadata


class BiasAuditRequest(BaseModel):
    jd_id: str | None = "jd_ai_eng"
    custom_jd: JDInput | None = None
    blind_mode: bool = True


class BiasAuditEntry(BaseModel):
    candidate_id: str
    original_label: str
    perturbed_label: str
    original_rank: int
    perturbed_rank: int
    rank_delta: int
    original_score: float
    perturbed_score: float
    score_delta: float


class BiasAuditResponse(BaseModel):
    jd_title: str
    blind_mode_enabled: bool
    rank_stability_pct: float
    max_rank_delta: int
    mean_score_drift: float
    top_5_rank_changes: int
    comparisons: list[BiasAuditEntry]
    trust: TrustMetadata


# --- Module 3: Onboard & Learn ---
class OnboardRequest(BaseModel):
    hire_name: str = Field(..., min_length=2, max_length=120)
    role_title: str = Field(..., min_length=2, max_length=120)
    entity: Literal["BazaarX", "LogiFlow", "BrandCraft"] = "BazaarX"
    start_date: str = "2027-01-05"
    department: str = "Engineering"
    manager_name: str = "Vikram Mehta"


class ChecklistTask(BaseModel):
    task_id: str
    title: str
    owner_team: str
    due_day: int
    category: str
    status: Literal["pending_approval", "approved", "rejected"] = "pending_approval"


class CourseRecommendation(BaseModel):
    course_id: str
    title: str
    provider: str
    category: str
    duration_hours: float
    mandatory: bool
    day_target: int
    reason: str


class OnboardArtifactsResponse(BaseModel):
    run_id: str
    hire_name: str
    role_title: str
    entity: str
    department: str
    start_date: str
    plan_30_60_90: dict[str, list[str]]
    recommended_courses: list[CourseRecommendation]
    welcome_email: dict[str, str]
    checklist_tasks: list[ChecklistTask]
    approval_status: Literal["pending_approval", "approved", "rejected"]
    item_approvals: dict[str, Literal["pending_approval", "approved", "rejected"]]
    trust: TrustMetadata


class ApprovalActionRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    item_key: str | None = None  # For granular onboard approval: plan | courses | email | tasks | all
    reviewer_note: str | None = None


# --- Module 4: Analytics ---
class AnalyticsQueryRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=1000)


class SentinelSQLResult(BaseModel):
    verdict: Literal["ALLOWED", "BLOCKED"]
    reason: str
    original_sql: str
    executed_sql: str | None = None
    rls_applied: str | None = None
    blocked_rules: list[str] = Field(default_factory=list)


class AnalyticsQueryResponse(BaseModel):
    question: str
    summary: str
    sql_gate: SentinelSQLResult
    columns: list[str] = Field(default_factory=list)
    rows: list[dict[str, Any]] = Field(default_factory=list)
    chart_type: Literal["bar", "line", "kpi", "table"] = "bar"
    chart_x_key: str | None = None
    chart_y_keys: list[str] = Field(default_factory=list)
    trust: TrustMetadata


# --- Audit Log ---
class AuditEntry(BaseModel):
    id: int
    audit_id: str
    timestamp: str
    module: str
    action: str
    role: str
    redacted_input: str
    pii_redacted_count: int
    pii_entities: list[str]
    tool_calls: list[str]
    approval_status: str
    latency_ms: float
    estimated_cost_usd: float
    prev_hash: str
    entry_hash: str


class AuditVerifyResponse(BaseModel):
    valid: bool
    total_entries: int
    broken_at_id: int | None = None
    latest_hash: str
    message: str
