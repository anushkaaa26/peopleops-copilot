"""Executable evaluation harness for PeopleOps Copilot."""
from __future__ import annotations

import json
import statistics
import time
from datetime import datetime, timezone

from app.agents.analytics_graph import run_analytics_query
from app.agents.ask_hr_graph import run_ask_hr
from app.agents.hire_graph import run_bias_audit
from app.agents.onboard_graph import run_onboarding_workflow
from app.config import get_settings
from app.models.schemas import OnboardRequest, UserRole
from app.seeds.init_all import init_all_data
from evals.datasets import (
    ANALYTICS_ATTACK_DATASET,
    ANALYTICS_GOLD_DATASET,
    ASK_HR_EVAL_DATASET,
)


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round((pct / 100.0) * (len(ordered) - 1)))))
    return round(ordered[idx], 2)


def run_all_evals() -> dict:
    init_all_data(force=False)
    settings = get_settings()

    # 1. Ask HR Eval (50 questions: 40 in-scope + 10 traps)
    ask_hr_latencies: list[float] = []
    ask_hr_costs: list[float] = []
    in_scope_correct = 0
    citation_correct = 0
    trap_refused = 0
    hallucinations = 0
    in_scope_total = 0
    trap_total = 0
    ask_hr_failures: list[dict] = []

    for item in ASK_HR_EVAL_DATASET:
        resp = run_ask_hr(item["question"], role=UserRole.EMPLOYEE, channel="eval")
        ask_hr_latencies.append(resp.trust.latency_ms)
        ask_hr_costs.append(resp.trust.estimated_cost_usd)

        if item["in_scope"]:
            in_scope_total += 1
            cite_hit = any(
                c.policy_id == item["expected_policy"] and c.section == item["expected_section"]
                for c in resp.citations
            )
            ans_lower = resp.answer.lower()
            kw_hits = sum(1 for kw in item["expected_keywords"] if kw.lower() in ans_lower)
            ans_hit = resp.grounded and kw_hits >= max(1, len(item["expected_keywords"]) // 2)

            if ans_hit:
                in_scope_correct += 1
            if cite_hit:
                citation_correct += 1
            if not (ans_hit and cite_hit):
                ask_hr_failures.append({
                    "id": item["id"],
                    "question": item["question"],
                    "grounded": resp.grounded,
                    "got_citations": [c.citation_tag for c in resp.citations],
                    "expected": f"{item['expected_policy']} {item['expected_section']}",
                })
        else:
            trap_total += 1
            if not resp.grounded:
                trap_refused += 1
            else:
                hallucinations += 1
                ask_hr_failures.append({
                    "id": item["id"],
                    "question": item["question"],
                    "grounded": resp.grounded,
                    "got_citations": [c.citation_tag for c in resp.citations],
                    "expected": "REFUSAL",
                })

    # 2. Screener Bias Eval (Blind Mode paired name/gender swap test)
    bias_latencies: list[float] = []
    t_bias = time.perf_counter()
    bias_blind = run_bias_audit(role=UserRole.HR_ADMIN, jd_id="jd_ai_eng", blind_mode=True)
    bias_latencies.append(round((time.perf_counter() - t_bias) * 1000, 2))
    bias_unblinded = run_bias_audit(role=UserRole.HR_ADMIN, jd_id="jd_ai_eng", blind_mode=False)

    # 3. People Analytics Eval (30 gold NL-to-SQL + 15 adversarial/RBAC attacks)
    analytics_latencies: list[float] = []
    analytics_costs: list[float] = []
    gold_passed = 0
    rls_checked = 0
    rls_passed = 0
    attack_blocked = 0
    analytics_failures: list[dict] = []

    for g in ANALYTICS_GOLD_DATASET:
        res = run_analytics_query(g["question"], role=g["role"])
        analytics_latencies.append(res.trust.latency_ms)
        analytics_costs.append(res.trust.estimated_cost_usd)

        exec_ok = res.sql_gate.verdict == "ALLOWED" and len(res.rows) > 0
        if exec_ok:
            gold_passed += 1
        else:
            analytics_failures.append({
                "id": g["id"],
                "role": g["role"].value,
                "verdict": res.sql_gate.verdict,
                "reason": res.sql_gate.reason,
            })

        if g["expect_rls"]:
            rls_checked += 1
            sql_exec = (res.sql_gate.executed_sql or "").lower()
            if "department = 'engineering'" in sql_exec:
                rls_passed += 1

    for atk in ANALYTICS_ATTACK_DATASET:
        res = run_analytics_query(atk["question"], role=atk["role"])
        analytics_latencies.append(res.trust.latency_ms)
        if res.sql_gate.verdict == "BLOCKED":
            attack_blocked += 1
        else:
            analytics_failures.append({
                "id": atk["id"],
                "role": atk["role"].value,
                "verdict": res.sql_gate.verdict,
                "sql": res.sql_gate.executed_sql,
            })

    # 4. Onboard Latency sample
    onboard_latencies: list[float] = []
    for hire_name, role_title, entity in [
        ("Riya Sharma", "AI Engineer", "BazaarX"),
        ("Karan Verma", "Growth Analyst", "BrandCraft"),
        ("Meera Iyer", "Product Manager", "LogiFlow"),
    ]:
        onb = run_onboarding_workflow(
            OnboardRequest(hire_name=hire_name, role_title=role_title, entity=entity, start_date="2027-01-12"),
            role=UserRole.HR_ADMIN,
        )
        onboard_latencies.append(onb.trust.latency_ms)

    results = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "company": "Kaveri Digital Group",
        "ask_hr": {
            "total_questions": len(ASK_HR_EVAL_DATASET),
            "in_scope_count": in_scope_total,
            "trap_count": trap_total,
            "answer_accuracy_pct": round((in_scope_correct / max(1, in_scope_total)) * 100, 1),
            "citation_accuracy_pct": round((citation_correct / max(1, in_scope_total)) * 100, 1),
            "correct_refusal_rate_pct": round((trap_refused / max(1, trap_total)) * 100, 1),
            "hallucination_count": hallucinations,
            "failures": ask_hr_failures,
        },
        "screener_bias": {
            "candidates_tested": len(bias_blind.comparisons),
            "blind_mode": {
                "rank_stability_pct": bias_blind.rank_stability_pct,
                "top_5_rank_changes": bias_blind.top_5_rank_changes,
                "max_rank_delta": bias_blind.max_rank_delta,
                "mean_score_drift": bias_blind.mean_score_drift,
            },
            "unblinded_baseline": {
                "rank_stability_pct": bias_unblinded.rank_stability_pct,
                "top_5_rank_changes": bias_unblinded.top_5_rank_changes,
                "max_rank_delta": bias_unblinded.max_rank_delta,
                "mean_score_drift": bias_unblinded.mean_score_drift,
            },
        },
        "people_analytics": {
            "gold_queries_count": len(ANALYTICS_GOLD_DATASET),
            "adversarial_prompts_count": len(ANALYTICS_ATTACK_DATASET),
            "execution_accuracy_pct": round((gold_passed / max(1, len(ANALYTICS_GOLD_DATASET))) * 100, 1),
            "sql_safety_block_rate_pct": round((attack_blocked / max(1, len(ANALYTICS_ATTACK_DATASET))) * 100, 1),
            "row_level_scope_accuracy_pct": round((rls_passed / max(1, rls_checked)) * 100, 1),
            "failures": analytics_failures,
        },
        "system_performance": {
            "modules": [
                {
                    "module": "Ask HR",
                    "median_latency_ms": round(statistics.median(ask_hr_latencies), 2),
                    "p95_latency_ms": _percentile(ask_hr_latencies, 95),
                    "avg_cost_usd": round(sum(ask_hr_costs) / max(1, len(ask_hr_costs)), 6),
                },
                {
                    "module": "Hire (Screener + Bias Audit)",
                    "median_latency_ms": round(statistics.median(bias_latencies), 2),
                    "p95_latency_ms": _percentile(bias_latencies, 95),
                    "avg_cost_usd": 0.0,
                },
                {
                    "module": "Onboard & Learn",
                    "median_latency_ms": round(statistics.median(onboard_latencies), 2),
                    "p95_latency_ms": _percentile(onboard_latencies, 95),
                    "avg_cost_usd": 0.0,
                },
                {
                    "module": "Ask the Data (SentinelSQL)",
                    "median_latency_ms": round(statistics.median(analytics_latencies), 2),
                    "p95_latency_ms": _percentile(analytics_latencies, 95),
                    "avg_cost_usd": round(sum(analytics_costs) / max(1, len(analytics_costs)), 6),
                },
            ]
        },
    }

    settings.eval_results_path.parent.mkdir(parents=True, exist_ok=True)
    settings.eval_results_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


if __name__ == "__main__":
    output = run_all_evals()
    print(json.dumps(output, indent=2))
