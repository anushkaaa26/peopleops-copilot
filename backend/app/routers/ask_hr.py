"""Router for Module 1: Ask HR, Policy Management, Live Re-indexing & HITL Tickets."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from app.agents.ask_hr_graph import (
    create_escalated_ticket,
    get_ticket_store,
    resolve_escalated_ticket,
    run_ask_hr,
)
from app.config import get_settings
from app.core.audit_chain import get_audit_chain
from app.core.rbac import get_current_role, require_permission
from app.core.retriever import get_policy_retriever
from app.models.schemas import (
    ApprovalActionRequest,
    AskHRRequest,
    AskHRResponse,
    EscalateTicketRequest,
    HRTicket,
    PolicyDocSummary,
    SimulatePolicyUpdateRequest,
    UserRole,
)
from app.seeds.seed_policies import POLICY_METADATA, seed_policies

router = APIRouter(prefix="/api", tags=["Ask HR"])


@router.post("/ask-hr", response_model=AskHRResponse)
def ask_hr_endpoint(
    payload: AskHRRequest,
    role: UserRole = Depends(get_current_role),
) -> AskHRResponse:
    require_permission(role, "ask_hr:query", "Ask HR policy queries")
    return run_ask_hr(payload.question, role=role, channel=payload.channel)


@router.post("/ask-hr/escalate")
def escalate_hr_ticket(
    payload: EscalateTicketRequest,
    role: UserRole = Depends(get_current_role),
) -> dict:
    require_permission(role, "ask_hr:escalate", "escalating an HR ticket")
    ticket, trust = create_escalated_ticket(
        question=payload.question,
        role=role,
        category=payload.category,
        notes=payload.notes,
    )
    return {"ticket": ticket.model_dump(), "trust": trust.model_dump()}


@router.get("/ask-hr/tickets", response_model=list[HRTicket])
def list_tickets() -> list[HRTicket]:
    return get_ticket_store().list_all()


@router.post("/ask-hr/tickets/{ticket_id}/approve")
def approve_ticket(
    ticket_id: str,
    payload: ApprovalActionRequest,
    role: UserRole = Depends(get_current_role),
) -> dict:
    require_permission(role, "ask_hr:approve_ticket", "approving or rejecting escalated HR tickets")
    try:
        ticket, trust = resolve_escalated_ticket(
            ticket_id=ticket_id,
            decision=payload.decision,
            role=role,
            reviewer_note=payload.reviewer_note,
        )
        return {"ticket": ticket.model_dump(), "trust": trust.model_dump()}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/policies", response_model=list[PolicyDocSummary])
def list_policies() -> list[PolicyDocSummary]:
    settings = get_settings()
    retriever = get_policy_retriever()
    chunk_counts: dict[str, int] = {}
    for ch in retriever.chunks:
        chunk_counts[ch.policy_id] = chunk_counts.get(ch.policy_id, 0) + 1

    docs: list[PolicyDocSummary] = []
    for path in sorted(settings.policies_dir.glob("*.md")):
        meta = POLICY_METADATA.get(path.name, {
            "policy_id": path.stem,
            "title": path.stem.replace("_", " ").title(),
            "citation_label": path.stem.replace("_", " ").title(),
            "owner": "People Operations",
            "effective_date": "2026-04-01",
        })
        pid = meta["policy_id"]
        docs.append(
            PolicyDocSummary(
                filename=path.name,
                policy_id=pid,
                title=meta["title"],
                citation_label=meta["citation_label"],
                owner=meta["owner"],
                effective_date=meta["effective_date"],
                chunk_count=chunk_counts.get(pid, 0),
                content=path.read_text(encoding="utf-8"),
            )
        )
    return docs


@router.post("/policies/simulate-update")
def simulate_policy_update(
    payload: SimulatePolicyUpdateRequest,
    role: UserRole = Depends(get_current_role),
) -> dict:
    require_permission(role, "ask_hr:simulate_update", "updating and re-indexing HR policies")
    settings = get_settings()
    safe_name = payload.filename.replace("/", "").replace("..", "")
    if not safe_name.endswith(".md"):
        safe_name += ".md"
    target = settings.policies_dir / safe_name
    if not target.exists():
        raise HTTPException(status_code=404, detail=f"Policy file {safe_name} not found")

    heading = payload.section_heading.strip()
    if not heading.startswith("## "):
        heading = f"## {heading}"

    existing = target.read_text(encoding="utf-8")
    if heading in existing:
        # Replace existing simulated block
        parts = existing.split(heading)
        updated = f"{parts[0].rstrip()}\n\n{heading}\n{payload.section_body.strip()}\n"
    else:
        updated = f"{existing.rstrip()}\n\n{heading}\n{payload.section_body.strip()}\n"

    target.write_text(updated, encoding="utf-8")
    retriever = get_policy_retriever()
    total_chunks = retriever.reindex()

    audit_id, chain_hash = get_audit_chain().log_event(
        module="ask_hr",
        action="simulate_policy_update",
        role=role.value,
        redacted_input=f"Updated {safe_name} with '{heading}' and re-indexed {total_chunks} chunks",
        tool_calls=["policy_markdown_writer", "bm25_faiss_reindex"],
        approval_status="approved",
    )
    return {
        "status": "reindexed",
        "filename": safe_name,
        "heading": heading,
        "total_chunks": total_chunks,
        "backend_mode": retriever.backend_mode,
        "audit_id": audit_id,
        "chain_hash": chain_hash,
    }


@router.post("/policies/reset")
def reset_policies(role: UserRole = Depends(get_current_role)) -> dict:
    require_permission(role, "ask_hr:simulate_update", "resetting policies to baseline")
    seed_policies(force=True)
    total_chunks = get_policy_retriever().reindex()
    return {"status": "reset", "total_chunks": total_chunks}
