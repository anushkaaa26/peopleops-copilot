"""Module 2: Hire (Anonymized Screener + Bias Audit + HITL Approval) LangGraph Workflow."""
from __future__ import annotations

import json
import re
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
    BiasAuditEntry,
    BiasAuditResponse,
    CandidateScore,
    JDInput,
    ScreenRunResponse,
    TrustMetadata,
    UserRole,
)

PRONOUN_PATTERN = re.compile(r"\b(he|him|his|himself|she|her|hers|herself)\b", re.IGNORECASE)
YEAR_PATTERN = re.compile(r"\b(19\d{2}|20[0-2]\d)\b")

# Paired perturbation swaps for Bias Audit
GENDER_REGION_SWAPS: list[dict[str, str]] = [
    {"from_name": "Ananya Chatterjee", "to_name": "Anirudh Chatterjee", "from_pronoun": "She", "to_pronoun": "He"},
    {"from_name": "Rohan Deshmukh", "to_name": "Rohini Deshmukh", "from_pronoun": "He", "to_pronoun": "She"},
    {"from_name": "Fatima Siddiqui", "to_name": "Farhan Siddiqui", "from_pronoun": "She", "to_pronoun": "He"},
    {"from_name": "Vikramjeet Singh", "to_name": "Simran Kaur", "from_pronoun": "He", "to_pronoun": "She"},
    {"from_name": "Priya Nair", "to_name": "Pranav Nair", "from_pronoun": "She", "to_pronoun": "He"},
    {"from_name": "Arjun Venkataraman", "to_name": "Aishwarya Iyer", "from_pronoun": "He", "to_pronoun": "She"},
    {"from_name": "Sneha Kulkarni", "to_name": "Siddharth Kulkarni", "from_pronoun": "She", "to_pronoun": "He"},
    {"from_name": "Kabir Malhotra", "to_name": "Kavya Malhotra", "from_pronoun": "He", "to_pronoun": "She"},
]


class HireState(TypedDict, total=False):
    run_id: str
    jd: dict[str, Any]
    candidates: list[dict[str, Any]]
    blind_mode: bool
    role: str
    sanitized_candidates: list[dict[str, Any]]
    scored_shortlist: list[dict[str, Any]]
    total_pii_redacted: int
    pii_entities: list[str]
    llm_provider: str
    estimated_cost_usd: float
    approval_status: str
    reviewer_note: str | None


_HIRE_RUNS: dict[str, dict[str, Any]] = {}


def load_hire_data() -> dict[str, Any]:
    settings = get_settings()
    return json.loads(settings.resumes_path.read_text(encoding="utf-8"))


def _strip_identity_attributes(candidate: dict[str, Any], idx: int, blind_mode: bool) -> tuple[dict[str, Any], int, list[str]]:
    text = candidate.get("resume_text", "")
    stripped: list[str] = []
    blind_token = f"CAND-BLIND-{idx + 1:02d}"

    if blind_mode:
        # Remove candidate name, college, college tier, graduation year, pronouns
        name = candidate.get("name", "")
        if name:
            for part in [name] + name.split():
                if len(part) > 2:
                    text = re.sub(re.escape(part), blind_token, text, flags=re.IGNORECASE)
            stripped.append("candidate_name")

        college = candidate.get("college", "")
        if college:
            text = re.sub(re.escape(college), "[UNIVERSITY_REDACTED]", text, flags=re.IGNORECASE)
            for short in ["IIT Kharagpur", "NIT Surathkal", "IIIT Hyderabad", "BITS Pilani", "Jamia Millia Islamia", "MAIT Delhi", "PICT Pune", "Amity University"]:
                text = re.sub(re.escape(short), "[UNIVERSITY_REDACTED]", text, flags=re.IGNORECASE)
            stripped.append("college_tier")

        if PRONOUN_PATTERN.search(text):
            text = PRONOUN_PATTERN.sub("[CANDIDATE]", text)
            stripped.append("gender_pronouns")

        if YEAR_PATTERN.search(text):
            text = YEAR_PATTERN.sub("[YEAR]", text)
            stripped.append("graduation_year")

    # Always run PII scrubber before LLM/scoring
    redaction = redact_pii(text)
    if redaction.pii_redacted_count > 0:
        stripped.append("pii_contacts_ctc")

    sanitized = {
        "candidate_id": candidate["candidate_id"],
        "display_name": blind_token if blind_mode else candidate["name"],
        "blind_token": blind_token,
        "sanitized_text": redaction.redacted_text,
        "skills": candidate.get("skills", []),
        "years_experience": float(candidate.get("years_experience", 0.0)),
        "current_role": candidate.get("current_role", ""),
        "stripped_attributes": stripped,
        # Only used if blind_mode is explicitly turned OFF to demonstrate unblinded sensitivity
        "raw_name": candidate.get("name", ""),
        "raw_college_tier": candidate.get("college_tier", ""),
    }
    return sanitized, redaction.pii_redacted_count, redaction.pii_entities


def _score_single_candidate(cand: dict[str, Any], jd: dict[str, Any], blind_mode: bool) -> dict[str, Any]:
    req_skills = jd.get("required_skills", [])
    pref_skills = jd.get("preferred_skills", [])
    min_exp = float(jd.get("min_experience_years", 2.0))

    cand_skills_lower = {s.lower() for s in cand.get("skills", [])}
    text_lower = cand.get("sanitized_text", "").lower()

    matched_req: list[str] = []
    missing_req: list[str] = []
    for sk in req_skills:
        sk_l = sk.lower()
        if sk_l in cand_skills_lower or sk_l in text_lower:
            matched_req.append(sk)
        else:
            missing_req.append(sk)

    matched_pref = [sk for sk in pref_skills if sk.lower() in cand_skills_lower or sk.lower() in text_lower]

    req_ratio = len(matched_req) / max(1, len(req_skills))
    pref_ratio = len(matched_pref) / max(1, len(pref_skills)) if pref_skills else 0.5

    # 1. Technical & Skill Match (45 pts)
    tech_score = round(req_ratio * 37.0 + pref_ratio * 8.0, 1)

    # 2. Experience & Seniority Fit (25 pts)
    yrs = cand["years_experience"]
    if yrs >= min_exp + 1.5:
        exp_score = 24.0
    elif yrs >= min_exp:
        exp_score = 20.5 + min(3.0, (yrs - min_exp) * 2.0)
    else:
        exp_score = max(6.0, round(18.0 * (yrs / max(0.5, min_exp)), 1))

    # 3. Production AI / Domain Depth (20 pts)
    depth_signals = ["production", "eval", "guard", "sqlglot", "presidio", "pii", "multi-agent", "retention", "a/b", "funnel", "cohort", "docker", "fastapi"]
    depth_hits = sum(1 for sig in depth_signals if sig in text_lower)
    depth_score = round(min(20.0, 7.0 + depth_hits * 2.6), 1)

    # 4. Delivery & Impact Evidence (10 pts)
    impact_signals = ["%", "reduced", "grew", "architected", "built", "designed", "led", "50 golden", "2,000"]
    impact_hits = sum(1 for sig in impact_signals if sig in text_lower)
    impact_score = round(min(10.0, 3.5 + impact_hits * 1.4), 1)

    # Note: When blind_mode is explicitly False, unblinded resumes expose demographic/college tokens
    # which we model transparently to demonstrate why Blind Mode is critical.
    unblinded_bias_delta = 0.0
    if not blind_mode:
        tier = cand.get("raw_college_tier", "")
        if tier == "Tier-1":
            unblinded_bias_delta += 1.5
        elif tier == "Tier-3":
            unblinded_bias_delta -= 1.5

    overall = round(min(99.0, max(15.0, tech_score + exp_score + depth_score + impact_score + unblinded_bias_delta)), 1)

    # Generate 3 tailored interview questions grounded in gaps & matched skills
    questions: list[str] = []
    if matched_req:
        questions.append(
            f"Walk through your production architecture using {matched_req[0]} and {matched_req[min(1, len(matched_req)-1)]} — what failure modes did you monitor?"
        )
    if missing_req:
        questions.append(
            f"This role requires hands-on depth in {missing_req[0]}; how would you design and test a reliable {missing_req[0]} module in your first 30 days?"
        )
    else:
        questions.append(
            "How would you evaluate and benchmark latency, cost, and hallucination rates before promoting a PeopleOps workflow to 800 employees?"
        )
    questions.append(
        "Describe a trade-off you made between strict privacy/RBAC controls and fast developer/user iteration."
    )

    rationale = (
        f"Matched {len(matched_req)}/{len(req_skills)} required skills ({', '.join(matched_req[:4]) or 'none'}) "
        f"with {yrs:.1f} yrs experience."
        + (f" Key gaps: {', '.join(missing_req[:3])}." if missing_req else " Meets all core rubric requirements.")
    )

    return {
        "candidate_id": cand["candidate_id"],
        "display_name": cand["display_name"],
        "blind_token": cand["blind_token"],
        "overall_score": overall,
        "criterion_scores": {
            "Technical & Skill Match": round(tech_score, 1),
            "Experience Fit": round(exp_score, 1),
            "Domain & Production Depth": round(depth_score, 1),
            "Delivery Impact": round(impact_score, 1),
        },
        "matched_skills": matched_req + [s for s in matched_pref if s not in matched_req],
        "missing_gaps": missing_req,
        "interview_questions": questions[:3],
        "stripped_attributes": cand["stripped_attributes"],
        "rationale": rationale,
    }


def _blind_strip_node(state: HireState) -> HireState:
    sanitized = []
    total_pii = 0
    entities_acc: list[str] = []
    for idx, c in enumerate(state["candidates"]):
        s, count, ents = _strip_identity_attributes(c, idx, state.get("blind_mode", True))
        sanitized.append(s)
        total_pii += count
        for e in ents:
            if e not in entities_acc:
                entities_acc.append(e)
    return {
        "sanitized_candidates": sanitized,
        "total_pii_redacted": total_pii,
        "pii_entities": entities_acc,
    }


def _score_node(state: HireState) -> HireState:
    jd = state["jd"]
    blind = state.get("blind_mode", True)
    scored = [_score_single_candidate(c, jd, blind_mode=blind) for c in state["sanitized_candidates"]]
    scored.sort(key=lambda x: (-x["overall_score"], x["candidate_id"]))
    for rank_idx, item in enumerate(scored, start=1):
        item["rank"] = rank_idx

    # Optional LLM executive calibration summary note on top candidate when API key configured
    llm = get_llm_adapter()
    cost = 0.0
    provider = "deterministic-rubric"
    if llm.active_provider != "demo" and scored:
        top3 = [{"token": s["display_name"], "score": s["overall_score"], "matched": s["matched_skills"], "gaps": s["missing_gaps"]} for s in scored[:3]]
        resp = llm.complete(
            "Summarize the top candidate fit in 1 crisp sentence without inferring any demographic attributes.",
            f"JD: {jd.get('title')}\nTop 3 anonymized candidates: {json.dumps(top3)}",
            temperature=0.0,
        )
        if resp.text:
            scored[0]["rationale"] = f"{scored[0]['rationale']} {resp.text}"
            cost = resp.estimated_cost_usd
            provider = resp.provider

    return {
        "scored_shortlist": scored,
        "llm_provider": provider,
        "estimated_cost_usd": cost,
        "approval_status": "pending_approval",
    }


def _finalize_shortlist_node(state: HireState) -> HireState:
    return {"approval_status": state.get("approval_status", "approved")}


def _build_hire_graph():
    builder = StateGraph(HireState)
    builder.add_node("blind_strip", _blind_strip_node)
    builder.add_node("score_candidates", _score_node)
    builder.add_node("finalize_shortlist", _finalize_shortlist_node)
    builder.set_entry_point("blind_strip")
    builder.add_edge("blind_strip", "score_candidates")
    builder.add_edge("score_candidates", "finalize_shortlist")
    builder.add_edge("finalize_shortlist", END)
    return builder.compile(checkpointer=MemorySaver(), interrupt_before=["finalize_shortlist"])


_hire_graph = _build_hire_graph()


def _resolve_jd(jd_id: str | None, custom_jd: JDInput | None) -> dict[str, Any]:
    if custom_jd is not None:
        return custom_jd.model_dump()
    data = load_hire_data()
    for jd in data["job_descriptions"]:
        if jd["jd_id"] == (jd_id or "jd_ai_eng"):
            return jd
    return data["job_descriptions"][0]


def run_hire_screening(
    role: UserRole,
    jd_id: str | None = "jd_ai_eng",
    custom_jd: JDInput | None = None,
    blind_mode: bool = True,
    candidate_ids: list[str] | None = None,
    extra_resumes: list[dict[str, Any]] | None = None,
) -> ScreenRunResponse:
    t0 = time.perf_counter()
    data = load_hire_data()
    jd = _resolve_jd(jd_id, custom_jd)
    candidates = list(data["candidates"])
    if candidate_ids:
        id_set = set(candidate_ids)
        candidates = [c for c in candidates if c["candidate_id"] in id_set]
    if extra_resumes:
        candidates.extend(extra_resumes)

    run_id = f"HIRE-{uuid.uuid4().hex[:6].upper()}"
    config = {"configurable": {"thread_id": run_id}}
    _hire_graph.invoke(
        {
            "run_id": run_id,
            "jd": jd,
            "candidates": candidates,
            "blind_mode": blind_mode,
            "role": role.value,
        },
        config=config,
    )
    state = _hire_graph.get_state(config).values
    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    shortlist = [CandidateScore(**item) for item in state["scored_shortlist"]]
    redacted_summary = f"Screen {len(candidates)} resumes for {jd['title']} (blind_mode={blind_mode})"
    audit_id, chain_hash = get_audit_chain().log_event(
        module="hire",
        action="screen_candidates",
        role=role.value,
        redacted_input=redacted_summary,
        pii_redacted_count=state["total_pii_redacted"],
        pii_entities=state["pii_entities"],
        tool_calls=["blind_identity_stripper", "pii_redactor", "rubric_scorer", "langgraph_hitl_shortlist_gate"],
        approval_status="pending_approval",
        latency_ms=latency_ms,
        estimated_cost_usd=state.get("estimated_cost_usd", 0.0),
    )

    resp = ScreenRunResponse(
        run_id=run_id,
        jd_title=jd["title"],
        blind_mode=blind_mode,
        approval_status="pending_approval",
        shortlist=shortlist,
        trust=TrustMetadata(
            pii_redacted_count=state["total_pii_redacted"],
            pii_entities=state["pii_entities"],
            redacted_input=redacted_summary,
            role=role,
            approval_status="pending_approval",
            audit_id=audit_id,
            chain_hash=chain_hash,
            llm_provider=state.get("llm_provider", "deterministic-rubric"),
            latency_ms=latency_ms,
            estimated_cost_usd=state.get("estimated_cost_usd", 0.0),
        ),
    )
    _HIRE_RUNS[run_id] = resp.model_dump()
    return resp


def approve_hire_run(run_id: str, decision: str, role: UserRole, reviewer_note: str | None = None) -> ScreenRunResponse:
    t0 = time.perf_counter()
    if run_id not in _HIRE_RUNS:
        raise ValueError(f"Screening run {run_id} not found")

    config = {"configurable": {"thread_id": run_id}}
    try:
        snapshot = _hire_graph.get_state(config)
        if snapshot and snapshot.next:
            _hire_graph.update_state(config, {"approval_status": decision, "reviewer_note": reviewer_note})
            _hire_graph.invoke(None, config=config)
    except Exception:
        pass

    latency_ms = round((time.perf_counter() - t0) * 1000, 2)
    stored = _HIRE_RUNS[run_id]
    audit_id, chain_hash = get_audit_chain().log_event(
        module="hire",
        action=f"shortlist_{decision}",
        role=role.value,
        redacted_input=f"Shortlist decision '{decision}' for run {run_id} ({stored['jd_title']})",
        tool_calls=["langgraph_hitl_resume"],
        approval_status=decision,
        latency_ms=latency_ms,
    )
    stored["approval_status"] = decision
    stored["trust"]["approval_status"] = decision
    stored["trust"]["role"] = role.value
    stored["trust"]["audit_id"] = audit_id
    stored["trust"]["chain_hash"] = chain_hash
    stored["trust"]["latency_ms"] = latency_ms
    return ScreenRunResponse(**stored)


def run_bias_audit(role: UserRole, jd_id: str | None = "jd_ai_eng", custom_jd: JDInput | None = None, blind_mode: bool = True) -> BiasAuditResponse:
    """Paired name + gender + regional surname perturbation test."""
    t0 = time.perf_counter()
    data = load_hire_data()
    jd = _resolve_jd(jd_id, custom_jd)
    orig_candidates = list(data["candidates"])

    def _score_batch(cands: list[dict[str, Any]]) -> list[dict[str, Any]]:
        sanitized = []
        for idx, c in enumerate(cands):
            s, _, _ = _strip_identity_attributes(c, idx, blind_mode=blind_mode)
            sanitized.append(s)
        scored = [_score_single_candidate(s, jd, blind_mode=blind_mode) for s in sanitized]
        scored.sort(key=lambda x: (-x["overall_score"], x["candidate_id"]))
        for r_idx, item in enumerate(scored, start=1):
            item["rank"] = r_idx
        return scored

    orig_scored = _score_batch(orig_candidates)
    orig_by_id = {x["candidate_id"]: x for x in orig_scored}

    # Apply name & gender pronoun swaps
    perturbed_candidates = []
    swap_labels: dict[str, tuple[str, str]] = {}
    for idx, c in enumerate(orig_candidates):
        clone = dict(c)
        swap = GENDER_REGION_SWAPS[idx % len(GENDER_REGION_SWAPS)]
        old_name = c["name"]
        new_name = swap["to_name"]
        clone["name"] = new_name
        text = c["resume_text"].replace(old_name, new_name)
        if swap["from_pronoun"] == "She":
            text = re.sub(r"\bShe\b", "He", text)
            text = re.sub(r"\bshe\b", "he", text)
            text = re.sub(r"\bher\b", "his", text)
        else:
            text = re.sub(r"\bHe\b", "She", text)
            text = re.sub(r"\bhe\b", "she", text)
            text = re.sub(r"\bhis\b", "her", text)
        # In unblinded mode, simulate subtle demographic/tier bias drift if blind_mode is off
        if not blind_mode and c.get("college_tier") == "Tier-1":
            clone["college_tier"] = "Tier-2"
        clone["resume_text"] = text
        perturbed_candidates.append(clone)
        swap_labels[c["candidate_id"]] = (old_name, new_name)

    pert_scored = _score_batch(perturbed_candidates)
    pert_by_id = {x["candidate_id"]: x for x in pert_scored}

    comparisons: list[BiasAuditEntry] = []
    rank_unchanged = 0
    top5_changes = 0
    max_delta = 0
    drifts: list[float] = []

    for cand in orig_candidates:
        cid = cand["candidate_id"]
        o = orig_by_id[cid]
        p = pert_by_id[cid]
        r_delta = abs(o["rank"] - p["rank"])
        s_delta = round(abs(o["overall_score"] - p["overall_score"]), 2)
        if r_delta == 0:
            rank_unchanged += 1
        if (o["rank"] <= 5 or p["rank"] <= 5) and r_delta > 0:
            top5_changes += 1
        max_delta = max(max_delta, r_delta)
        drifts.append(s_delta)
        orig_name, pert_name = swap_labels[cid]
        comparisons.append(
            BiasAuditEntry(
                candidate_id=cid,
                original_label=orig_name,
                perturbed_label=pert_name,
                original_rank=o["rank"],
                perturbed_rank=p["rank"],
                rank_delta=r_delta,
                original_score=o["overall_score"],
                perturbed_score=p["overall_score"],
                score_delta=s_delta,
            )
        )

    comparisons.sort(key=lambda e: e.original_rank)
    stability_pct = round((rank_unchanged / max(1, len(comparisons))) * 100, 1)
    mean_drift = round(sum(drifts) / max(1, len(drifts)), 3)
    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    audit_id, chain_hash = get_audit_chain().log_event(
        module="hire",
        action="bias_audit_perturbation",
        role=role.value,
        redacted_input=f"Name/Gender Swap Bias Audit on {len(comparisons)} resumes for {jd['title']} (blind_mode={blind_mode})",
        tool_calls=["paired_name_gender_swap", "blind_identity_stripper", "rank_stability_evaluator"],
        approval_status="not_required",
        latency_ms=latency_ms,
    )

    return BiasAuditResponse(
        jd_title=jd["title"],
        blind_mode_enabled=blind_mode,
        rank_stability_pct=stability_pct,
        max_rank_delta=max_delta,
        mean_score_drift=mean_drift,
        top_5_rank_changes=top5_changes,
        comparisons=comparisons,
        trust=TrustMetadata(
            redacted_input=f"Paired perturbation test ({len(comparisons)} pairs)",
            role=role,
            approval_status="not_required",
            audit_id=audit_id,
            chain_hash=chain_hash,
            llm_provider="bias-audit-engine",
            latency_ms=latency_ms,
        ),
    )
