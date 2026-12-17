"""Router for Module 3: Onboard & Learn (30-60-90, Course Catalog, HITL Approval)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.agents.onboard_graph import (
    approve_onboarding_run,
    load_courses,
    run_onboarding_workflow,
)
from app.core.rbac import get_current_role, require_permission
from app.models.schemas import (
    ApprovalActionRequest,
    OnboardArtifactsResponse,
    OnboardRequest,
    UserRole,
)

router = APIRouter(prefix="/api/onboard", tags=["Onboard & Learn"])


@router.get("/courses")
def get_course_catalog(role: UserRole = Depends(get_current_role)) -> list[dict]:
    require_permission(role, "onboard:view_catalog", "viewing the Kaveri Learning Catalog")
    return load_courses()


@router.post("/generate", response_model=OnboardArtifactsResponse)
def generate_onboarding(
    payload: OnboardRequest,
    role: UserRole = Depends(get_current_role),
) -> OnboardArtifactsResponse:
    require_permission(role, "onboard:generate", "generating employee onboarding workflows")
    return run_onboarding_workflow(payload, role=role)


@router.post("/runs/{run_id}/approve", response_model=OnboardArtifactsResponse)
def approve_onboarding(
    run_id: str,
    payload: ApprovalActionRequest,
    role: UserRole = Depends(get_current_role),
) -> OnboardArtifactsResponse:
    require_permission(role, "onboard:approve", "approving onboarding emails, plans, and IT provisioning tasks")
    try:
        return approve_onboarding_run(
            run_id=run_id,
            decision=payload.decision,
            role=role,
            item_key=payload.item_key or "all",
            reviewer_note=payload.reviewer_note,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
