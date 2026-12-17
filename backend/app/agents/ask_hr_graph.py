"""Module 1: Ask HR LangGraph Workflow with Strict Grounding & HITL Ticket Escalation."""
from __future__ import annotations

import json
import sqlite3
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from app.config import get_settings
from app.core.audit_chain import get_audit_chain
from app.core.llm_adapter import get_llm_adapter
from app.core.pii_redactor import redact_pii
from app.core.retriever import RetrievedChunk, get_policy_retriever
from app.models.schemas import AskHRResponse, HRTicket, PolicyCitation, TrustMetadata, UserRole


class AskHRState(TypedDict, total=False):
    raw_question: str
    redacted_question: str
    pii_redacted_count: int
    pii_entities: list[str]
    role: str
    channel: str
    retrieved: list[dict[str, Any]]
    top_confidence: float
    grounded: bool
    answer: str
    refusal_reason: str | None
    citations: list[dict[str, Any]]
    llm_provider: str
    estimated_cost_usd: float


class TicketState(TypedDict, total=False):
    ticket_id: str
    question: str
    redacted_question: str
    role: str
    category: str
    notes: str | None
    created_at: str
    decision: str  # pending_approval | approved | rejected
    reviewer_note: str | None


class TicketStore:
    """SQLite persistence for escalated HR tickets backed by LangGraph HITL."""

    def __init__(self, db_path: Path | None = None) -> None:
        settings = get_settings()
        self.db_path = db_path or (settings.data_dir / "tickets.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        conn = self._connect()
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS hr_tickets (
                    ticket_id TEXT PRIMARY KEY,
                    question TEXT NOT NULL,
                    redacted_question TEXT NOT NULL,
                    role TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    category TEXT NOT NULL,
                    notes TEXT
                )
            """)
            conn.commit()
        finally:
            conn.close()

    def upsert(self, ticket: HRTicket) -> None:
        conn = self._connect()
        try:
            conn.execute(
                """
                INSERT INTO hr_tickets (ticket_id, question, redacted_question, role, status, created_at, category, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(ticket_id) DO UPDATE SET status=excluded.status, notes=excluded.notes
                """,
                (
                    ticket.ticket_id,
                    ticket.question,
                    ticket.redacted_question,
                    ticket.role,
                    ticket.status,
                    ticket.created_at,
                    ticket.category,
                    ticket.notes,
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def get(self, ticket_id: str) -> HRTicket | None:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM hr_tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
            return HRTicket(**dict(row)) if row else None
        finally:
            conn.close()

    def list_all(self, limit: int = 50) -> list[HRTicket]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM hr_tickets ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
            return [HRTicket(**dict(r)) for r in rows]
        finally:
            conn.close()


_ticket_store: TicketStore | None = None


def get_ticket_store() -> TicketStore:
    global _ticket_store
    if _ticket_store is None:
        _ticket_store = TicketStore()
    return _ticket_store


def _redact_node(state: AskHRState) -> AskHRState:
    res = redact_pii(state["raw_question"])
    return {
        "redacted_question": res.redacted_text,
        "pii_redacted_count": res.pii_redacted_count,
        "pii_entities": res.pii_entities,
    }


def _retrieve_node(state: AskHRState) -> AskHRState:
    settings = get_settings()
    retriever = get_policy_retriever()
    hits: list[RetrievedChunk] = retriever.search(state["redacted_question"], top_k=settings.top_k_chunks)

    serialized = [
        {
            "policy_id": h.chunk.policy_id,
            "policy_title": h.chunk.policy_title,
            "section": h.chunk.section,
            "section_heading": h.chunk.section_heading,
            "citation_tag": h.chunk.citation_tag,
            "score": h.hybrid_score,
            "grounding_ratio": h.grounding_ratio,
            "snippet": h.chunk.content,
        }
        for h in hits
    ]
    top_conf = hits[0].hybrid_score if hits else 0.0
    return {"retrieved": serialized, "top_confidence": top_conf}


def _route_grounding(state: AskHRState) -> str:
    settings = get_settings()
    hits = state.get("retrieved") or []
    top_conf = state.get("top_confidence", 0.0)
    top_grounding = hits[0].get("grounding_ratio", 0.0) if hits else 0.0
    if not hits or top_conf < max(settings.ask_hr_min_score, 0.34) or top_grounding < 0.48:
        return "refuse"
    return "answer"


def _format_offline_answer(question: str, top_hits: list[dict[str, Any]]) -> str:
    """Deterministic policy-grounded synthesizer when external LLM key is absent."""
    primary = top_hits[0]
    cite = primary["citation_tag"]
    lines = [line.strip() for line in primary["snippet"].splitlines() if line.strip()]
    body = " ".join(lines[:5])
    answer = f"Based on **{primary['policy_title']} — {primary['section_heading']}** {cite}: {body}"

    if len(top_hits) > 1 and top_hits[1]["score"] >= 0.32 and top_hits[1]["grounding_ratio"] >= 0.40:
        sec = top_hits[1]
        sec_lines = [l.strip() for l in sec["snippet"].splitlines() if l.strip()]
        if sec_lines:
            answer += f"\n\nAdditionally, per **{sec['section_heading']}** {sec['citation_tag']}: {' '.join(sec_lines[:5])}"

    return answer


def _answer_node(state: AskHRState) -> AskHRState:
    hits = state.get("retrieved") or []
    top_hits = hits[:3]
    llm = get_llm_adapter()

    context_blocks = "\n\n".join(
        f"{h['citation_tag']} {h['section_heading']}\n{h['snippet']}"
        for h in top_hits
    )
    sys_prompt = (
        "You are PeopleOps Copilot for Kaveri Digital Group (BazaarX, LogiFlow, BrandCraft). "
        "Answer ONLY using the provided policy excerpts. Always include exact inline section citations "
        "like [Leave Policy §2.1]. Never invent facts outside the provided text."
    )
    user_prompt = f"Question: {state['redacted_question']}\n\nPolicy Excerpts:\n{context_blocks}"
    resp = llm.complete(sys_prompt, user_prompt, temperature=0.0)

    if resp.text:
        answer = resp.text
        provider = resp.provider
        cost = resp.estimated_cost_usd
    else:
        answer = _format_offline_answer(state["redacted_question"], top_hits)
        provider = resp.provider
        cost = resp.estimated_cost_usd

    citations = [
        {
            "policy_id": h["policy_id"],
            "policy_title": h["policy_title"],
            "section": h["section"],
            "citation_tag": h["citation_tag"],
            "score": h["score"],
            "snippet": h["snippet"][:340] + ("..." if len(h["snippet"]) > 340 else ""),
        }
        for h in top_hits
        if h["score"] >= 0.22 and h["grounding_ratio"] >= 0.20
    ]
    if not citations and top_hits:
        h = top_hits[0]
        citations = [{
            "policy_id": h["policy_id"],
            "policy_title": h["policy_title"],
            "section": h["section"],
            "citation_tag": h["citation_tag"],
            "score": h["score"],
            "snippet": h["snippet"][:340],
        }]

    return {
        "grounded": True,
        "answer": answer,
        "refusal_reason": None,
        "citations": citations,
        "llm_provider": provider,
        "estimated_cost_usd": cost,
    }


def _refuse_node(state: AskHRState) -> AskHRState:
    conf = state.get("top_confidence", 0.0)
    reason = (
        f"Retrieval confidence ({conf:.2f}) is below Kaveri Digital Group's grounding threshold. "
        "This topic is not covered in the 6 official HR policy handbooks."
    )
    answer = (
        "I cannot answer this reliably because it is not covered in Kaveri Digital Group's official "
        "policy handbooks (and PeopleOps Copilot will not guess or hallucinate HR policy). "
        "You can click **Escalate to HR Ticket** below to route this directly to People Operations for human review."
    )
    return {
        "grounded": False,
        "answer": answer,
        "refusal_reason": reason,
        "citations": [],
        "llm_provider": "grounding-gate",
        "estimated_cost_usd": 0.0,
    }


def _build_ask_hr_graph():
    builder = StateGraph(AskHRState)
    builder.add_node("redact", _redact_node)
    builder.add_node("retrieve", _retrieve_node)
    builder.add_node("answer", _answer_node)
    builder.add_node("refuse", _refuse_node)
    builder.set_entry_point("redact")
    builder.add_edge("redact", "retrieve")
    builder.add_conditional_edges("retrieve", _route_grounding, {"answer": "answer", "refuse": "refuse"})
    builder.add_edge("answer", END)
    builder.add_edge("refuse", END)
    return builder.compile()


# --- LangGraph HITL Ticket Escalation Graph ---
def _stage_ticket_node(state: TicketState) -> TicketState:
    return {"decision": "pending_approval"}


def _dispatch_ticket_node(state: TicketState) -> TicketState:
    ticket = HRTicket(
        ticket_id=state["ticket_id"],
        question=state["redacted_question"],
        redacted_question=state["redacted_question"],
        role=state["role"],
        status=state.get("decision", "approved"),  # type: ignore[arg-type]
        created_at=state["created_at"],
        category=state.get("category", "HR Policy Clarification"),
        notes=state.get("reviewer_note") or state.get("notes"),
    )
    get_ticket_store().upsert(ticket)
    return {}


def _build_ticket_graph():
    builder = StateGraph(TicketState)
    builder.add_node("stage_ticket", _stage_ticket_node)
    builder.add_node("dispatch_ticket", _dispatch_ticket_node)
    builder.set_entry_point("stage_ticket")
    builder.add_edge("stage_ticket", "dispatch_ticket")
    builder.add_edge("dispatch_ticket", END)
    return builder.compile(checkpointer=MemorySaver(), interrupt_before=["dispatch_ticket"])


_ask_hr_graph = _build_ask_hr_graph()
_ticket_graph = _build_ticket_graph()


def run_ask_hr(question: str, role: UserRole, channel: str = "web") -> AskHRResponse:
    t0 = time.perf_counter()
    final_state = _ask_hr_graph.invoke({
        "raw_question": question,
        "role": role.value,
        "channel": channel,
    })
    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    citations = [PolicyCitation(**c) for c in final_state.get("citations", [])]
    audit_id, chain_hash = get_audit_chain().log_event(
        module="ask_hr" if channel == "web" else "telegram",
        action="policy_query" if final_state.get("grounded") else "policy_refusal",
        role=role.value,
        redacted_input=final_state["redacted_question"],
        pii_redacted_count=final_state["pii_redacted_count"],
        pii_entities=final_state["pii_entities"],
        tool_calls=["pii_redactor", "hybrid_bm25_faiss_retriever", "grounding_gate"],
        approval_status="not_required",
        latency_ms=latency_ms,
        estimated_cost_usd=final_state.get("estimated_cost_usd", 0.0),
    )

    return AskHRResponse(
        answer=final_state["answer"],
        grounded=bool(final_state.get("grounded")),
        refusal_reason=final_state.get("refusal_reason"),
        confidence=round(float(final_state.get("top_confidence", 0.0)), 3),
        citations=citations,
        pending_ticket=None,
        trust=TrustMetadata(
            pii_redacted_count=final_state["pii_redacted_count"],
            pii_entities=final_state["pii_entities"],
            redacted_input=final_state["redacted_question"],
            role=role,
            approval_status="not_required",
            audit_id=audit_id,
            chain_hash=chain_hash,
            llm_provider=final_state.get("llm_provider", "demo"),
            latency_ms=latency_ms,
            estimated_cost_usd=final_state.get("estimated_cost_usd", 0.0),
        ),
    )


def create_escalated_ticket(question: str, role: UserRole, category: str = "HR Policy Clarification", notes: str | None = None) -> tuple[HRTicket, TrustMetadata]:
    t0 = time.perf_counter()
    redaction = redact_pii(question)
    ticket_id = f"TKT-{uuid.uuid4().hex[:6].upper()}"
    created_at = datetime.now(timezone.utc).isoformat()
    config = {"configurable": {"thread_id": ticket_id}}

    # Invokes LangGraph and pauses before dispatch_ticket (Pending Approval)
    _ticket_graph.invoke(
        {
            "ticket_id": ticket_id,
            "question": redaction.redacted_text,
            "redacted_question": redaction.redacted_text,
            "role": role.value,
            "category": category,
            "notes": notes,
            "created_at": created_at,
        },
        config=config,
    )

    ticket = HRTicket(
        ticket_id=ticket_id,
        question=redaction.redacted_text,
        redacted_question=redaction.redacted_text,
        role=role.value,
        status="pending_approval",
        created_at=created_at,
        category=category,
        notes=notes,
    )
    get_ticket_store().upsert(ticket)
    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    audit_id, chain_hash = get_audit_chain().log_event(
        module="ask_hr",
        action="escalate_hr_ticket",
        role=role.value,
        redacted_input=redaction.redacted_text,
        pii_redacted_count=redaction.pii_redacted_count,
        pii_entities=redaction.pii_entities,
        tool_calls=["pii_redactor", "langgraph_hitl_ticket_interrupt"],
        approval_status="pending_approval",
        latency_ms=latency_ms,
        estimated_cost_usd=0.0,
    )
    trust = TrustMetadata(
        pii_redacted_count=redaction.pii_redacted_count,
        pii_entities=redaction.pii_entities,
        redacted_input=redaction.redacted_text,
        role=role,
        approval_status="pending_approval",
        audit_id=audit_id,
        chain_hash=chain_hash,
        llm_provider="langgraph-hitl",
        latency_ms=latency_ms,
        estimated_cost_usd=0.0,
    )
    return ticket, trust


def resolve_escalated_ticket(ticket_id: str, decision: str, role: UserRole, reviewer_note: str | None = None) -> tuple[HRTicket, TrustMetadata]:
    t0 = time.perf_counter()
    store = get_ticket_store()
    existing = store.get(ticket_id)
    if existing is None:
        raise ValueError(f"Ticket {ticket_id} not found")

    config = {"configurable": {"thread_id": ticket_id}}
    try:
        snapshot = _ticket_graph.get_state(config)
        if snapshot and snapshot.next:
            _ticket_graph.update_state(config, {"decision": decision, "reviewer_note": reviewer_note})
            _ticket_graph.invoke(None, config=config)
    except Exception:
        pass

    updated = existing.model_copy(update={"status": decision, "notes": reviewer_note or existing.notes})
    store.upsert(updated)
    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    audit_id, chain_hash = get_audit_chain().log_event(
        module="ask_hr",
        action=f"ticket_{decision}",
        role=role.value,
        redacted_input=f"Ticket {ticket_id}: {updated.redacted_question}",
        tool_calls=["langgraph_hitl_resume"],
        approval_status=decision,
        latency_ms=latency_ms,
    )
    trust = TrustMetadata(
        redacted_input=updated.redacted_question,
        role=role,
        approval_status=decision,  # type: ignore[arg-type]
        audit_id=audit_id,
        chain_hash=chain_hash,
        llm_provider="langgraph-hitl",
        latency_ms=latency_ms,
    )
    return updated, trust
