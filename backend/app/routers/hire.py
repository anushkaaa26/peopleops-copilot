"""Router for Module 2: Hire (Anonymized Screener, PDF Upload, Bias Audit, HITL Approval)."""
from __future__ import annotations

import io
import uuid
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pypdf import PdfReader

from app.agents.hire_graph import (
    approve_hire_run,
    load_hire_data,
    run_bias_audit,
    run_hire_screening,
)
from app.core.rbac import get_current_role, require_permission
from app.models.schemas import (
    ApprovalActionRequest,
    BiasAuditRequest,
    BiasAuditResponse,
    ScreenRequest,
    ScreenRunResponse,
    UserRole,
)

router = APIRouter(prefix="/api/hire", tags=["Hire"])


@router.get("/data")
def get_hire_seed_data(role: UserRole = Depends(get_current_role)) -> dict:
    require_permission(role, "hire:view", "viewing job descriptions and candidate pipeline")
    data = load_hire_data()
    # Return safe overview of candidates (show name only to authorized Manager/HR roles, plus metadata)
    return {
        "job_descriptions": data["job_descriptions"],
        "candidates": [
            {
                "candidate_id": c["candidate_id"],
                "name": c["name"],
                "current_role": c["current_role"],
                "years_experience": c["years_experience"],
                "college": c["college"],
                "college_tier": c["college_tier"],
                "skills": c["skills"],
                "resume_preview": c["resume_text"][:220] + "...",
            }
            for c in data["candidates"]
        ],
    }


@router.post("/screen", response_model=ScreenRunResponse)
def screen_candidates(
    payload: ScreenRequest,
    role: UserRole = Depends(get_current_role),
) -> ScreenRunResponse:
    require_permission(role, "hire:screen", "running candidate screening")
    return run_hire_screening(
        role=role,
        jd_id=payload.jd_id,
        custom_jd=payload.custom_jd,
        blind_mode=payload.blind_mode,
        candidate_ids=payload.candidate_ids,
    )


@router.post("/upload-and-screen", response_model=ScreenRunResponse)
async def upload_and_screen(
    file: UploadFile = File(...),
    jd_id: str = Form("jd_ai_eng"),
    blind_mode: bool = Form(True),
    role: UserRole = Depends(get_current_role),
) -> ScreenRunResponse:
    require_permission(role, "hire:screen", "uploading and screening resumes")
    raw_bytes = await file.read()
    filename = (file.filename or "uploaded_resume.txt").lower()

    if filename.endswith(".pdf"):
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Failed to parse PDF: {exc}") from exc
    else:
        text = raw_bytes.decode("utf-8", errors="ignore").strip()

    if not text:
        raise HTTPException(status_code=400, detail="Uploaded resume contained no readable text.")

    first_line = text.splitlines()[0].strip()[:60] or "Uploaded Candidate"
    extra_candidate = {
        "candidate_id": f"CAND-UP-{uuid.uuid4().hex[:4].upper()}",
        "name": first_line,
        "college": "",
        "college_tier": "Unknown",
        "years_experience": 4.0,
        "current_role": "Uploaded Resume",
        "skills": [w for w in ["Python", "FastAPI", "LangGraph", "RAG", "SQL", "DuckDB", "LLMs", "Evaluation", "Docker", "Next.js", "TypeScript", "Product Management"] if w.lower() in text.lower()],
        "resume_text": text,
    }
    return run_hire_screening(
        role=role,
        jd_id=jd_id,
        blind_mode=blind_mode,
        extra_resumes=[extra_candidate],
    )


@router.post("/bias-audit", response_model=BiasAuditResponse)
def bias_audit_endpoint(
    payload: BiasAuditRequest,
    role: UserRole = Depends(get_current_role),
) -> BiasAuditResponse:
    require_permission(role, "hire:bias_audit", "running name & gender swap bias audit")
    return run_bias_audit(
        role=role,
        jd_id=payload.jd_id,
        custom_jd=payload.custom_jd,
        blind_mode=payload.blind_mode,
    )


@router.post("/runs/{run_id}/approve", response_model=ScreenRunResponse)
def approve_shortlist(
    run_id: str,
    payload: ApprovalActionRequest,
    role: UserRole = Depends(get_current_role),
) -> ScreenRunResponse:
    require_permission(role, "hire:approve", "approving or rejecting hiring shortlists")
    try:
        return approve_hire_run(run_id, payload.decision, role=role, reviewer_note=payload.reviewer_note)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
