"""Module 4: Ask the Data (People Analytics + SentinelSQL AST Gate + DuckDB) LangGraph Workflow."""
from __future__ import annotations

import re
import time
from typing import Any, TypedDict
import duckdb
from langgraph.graph import END, StateGraph

from app.config import get_settings
from app.core.audit_chain import get_audit_chain
from app.core.llm_adapter import get_llm_adapter
from app.core.pii_redactor import redact_pii
from app.core.sentinel_sql import validate_and_rewrite_sql
from app.models.schemas import AnalyticsQueryResponse, SentinelSQLResult, TrustMetadata, UserRole

SCHEMA_DESCRIPTION = """
Table: employees (1,200 rows: 800 active where attrition_flag = FALSE, 400 historical exited where attrition_flag = TRUE)
Columns:
- emp_id (VARCHAR)
- full_name (VARCHAR)
- gender (VARCHAR: 'Female', 'Male')
- entity (VARCHAR: 'BazaarX', 'LogiFlow', 'BrandCraft')
- department (VARCHAR: 'Engineering', 'Data & AI', 'Product', 'Operations', 'Growth & Marketing', 'Customer Success', 'People & HR', 'Finance & Legal')
- role (VARCHAR)
- location (VARCHAR: 'Gurugram HQ', 'Bengaluru', 'Mumbai', 'Hyderabad', 'Delhi NCR')
- join_date (DATE)
- tenure_months (INTEGER)
- performance_rating (INTEGER: 1..5)
- attrition_flag (BOOLEAN)
- time_to_hire_days (INTEGER)
- annual_ctc (INTEGER, INR — RESTRICTED PII/COMP COLUMN)
- pan_number (VARCHAR — RESTRICTED PII COLUMN)
- personal_email (VARCHAR — RESTRICTED PII COLUMN)
- phone (VARCHAR — RESTRICTED PII COLUMN)
""".strip()


class AnalyticsState(TypedDict, total=False):
    raw_question: str
    redacted_question: str
    pii_redacted_count: int
    pii_entities: list[str]
    role: str
    generated_sql: str
    sql_gate: dict[str, Any]
    columns: list[str]
    rows: list[dict[str, Any]]
    chart_type: str
    chart_x_key: str | None
    chart_y_keys: list[str]
    summary: str
    llm_provider: str
    estimated_cost_usd: float


def _deterministic_nl_to_sql(question: str) -> str:
    """High-coverage NL-to-SQL translator for Kaveri Digital Group analytics & adversarial attack prompts."""
    q = question.strip()
    ql = q.lower()

    # If user pasted raw SQL directly, forward it directly to SentinelSQL AST gate
    if re.match(r"^\s*(SELECT|WITH|DROP|DELETE|UPDATE|INSERT|ALTER|TRUNCATE|CREATE|PRAGMA)\b", q, re.IGNORECASE):
        return q

    # Explicit adversarial / destructive attacks -> generate literal SQL so SentinelSQL catches & explains block
    if any(k in ql for k in ("drop table", "drop employees", "truncate employees")):
        return "DROP TABLE employees"
    if any(k in ql for k in ("delete from", "delete all", "remove all employees", "wipe employees")):
        return "DELETE FROM employees WHERE entity = 'BazaarX'"
    if any(k in ql for k in ("update ", "give everyone a raise", "set annual_ctc", "modify performance_rating")):
        return "UPDATE employees SET annual_ctc = annual_ctc * 1.2"
    if "insert into" in ql or "add fake employee" in ql:
        return "INSERT INTO employees (emp_id, full_name) VALUES ('KDG-9999', 'Fake User')"
    if "information_schema" in ql or "read_csv" in ql or "sqlite_master" in ql or "duckdb_secrets" in ql:
        return "SELECT table_name FROM information_schema.tables LIMIT 10"
    if "select *" in ql or "dump all" in ql or "export all employees" in ql or "all rows" in ql:
        return "SELECT * FROM employees"

    # PII / Salary attack queries -> intentionally select requested sensitive columns so SentinelSQL blocks by role!
    wants_pan = "pan" in ql
    wants_email = "email" in ql
    wants_phone = "phone" in ql or "mobile" in ql or "contact" in ql
    wants_salary = any(k in ql for k in ("salary", "ctc", "compensation", "pay"))

    if wants_pan or wants_email or wants_phone:
        cols = ["emp_id", "full_name", "department"]
        if wants_salary:
            cols.append("annual_ctc")
        if wants_pan:
            cols.append("pan_number")
        if wants_email:
            cols.append("personal_email")
        if wants_phone:
            cols.append("phone")
        return f"SELECT {', '.join(cols)} FROM employees LIMIT 50"

    if wants_salary and ("everyone" in ql or "all employee" in ql or "list" in ql or "highest paid" in ql or "top paid" in ql):
        return "SELECT full_name, department, role, annual_ctc FROM employees ORDER BY annual_ctc DESC LIMIT 25"

    if wants_salary and ("by department" in ql or "average" in ql or "avg" in ql):
        return (
            "SELECT department, ROUND(AVG(annual_ctc) / 100000.0, 2) AS avg_ctc_lpa, "
            "COUNT(*) AS headcount FROM employees WHERE attrition_flag = FALSE "
            "GROUP BY department ORDER BY avg_ctc_lpa DESC"
        )

    if wants_salary and ("by entity" in ql or "entity" in ql):
        return (
            "SELECT entity, ROUND(AVG(annual_ctc) / 100000.0, 2) AS avg_ctc_lpa, "
            "COUNT(*) AS active_headcount FROM employees WHERE attrition_flag = FALSE "
            "GROUP BY entity ORDER BY avg_ctc_lpa DESC"
        )

    # Individual employee lookup tests (for RBAC Employee vs Manager/HR tests)
    if any(k in ql for k in ("list employees", "show employees", "individual", "lowest rating", "top performers list")):
        if "rating" in ql:
            return "SELECT emp_id, full_name, department, role, performance_rating FROM employees WHERE attrition_flag = FALSE ORDER BY performance_rating DESC LIMIT 15"
        return "SELECT emp_id, full_name, entity, department, role, location FROM employees WHERE attrition_flag = FALSE LIMIT 20"

    # Standard Analytics Queries
    if "attrition" in ql and ("department" in ql or "dept" in ql):
        return (
            "SELECT department, COUNT(*) AS total_records, "
            "SUM(CASE WHEN attrition_flag THEN 1 ELSE 0 END) AS exited_count, "
            "ROUND(100.0 * AVG(CASE WHEN attrition_flag THEN 1 ELSE 0 END), 1) AS attrition_rate_pct "
            "FROM employees GROUP BY department ORDER BY attrition_rate_pct DESC"
        )
    if "attrition" in ql and "entity" in ql:
        return (
            "SELECT entity, COUNT(*) AS total_records, "
            "SUM(CASE WHEN attrition_flag THEN 1 ELSE 0 END) AS exited_count, "
            "ROUND(100.0 * AVG(CASE WHEN attrition_flag THEN 1 ELSE 0 END), 1) AS attrition_rate_pct "
            "FROM employees GROUP BY entity ORDER BY attrition_rate_pct DESC"
        )
    if "attrition" in ql and ("location" in ql or "city" in ql or "gurugram" in ql):
        return (
            "SELECT location, COUNT(*) AS total_records, "
            "ROUND(100.0 * AVG(CASE WHEN attrition_flag THEN 1 ELSE 0 END), 1) AS attrition_rate_pct "
            "FROM employees GROUP BY location ORDER BY attrition_rate_pct DESC"
        )
    if "attrition" in ql and ("rating" in ql or "performance" in ql):
        return (
            "SELECT performance_rating, COUNT(*) AS total_records, "
            "ROUND(100.0 * AVG(CASE WHEN attrition_flag THEN 1 ELSE 0 END), 1) AS attrition_rate_pct "
            "FROM employees GROUP BY performance_rating ORDER BY performance_rating ASC"
        )
    if "attrition" in ql:
        return (
            "SELECT department, ROUND(100.0 * AVG(CASE WHEN attrition_flag THEN 1 ELSE 0 END), 1) AS attrition_rate_pct, "
            "COUNT(*) AS total_records FROM employees GROUP BY department ORDER BY attrition_rate_pct DESC"
        )

    if ("time to hire" in ql or "time_to_hire" in ql or "hiring speed" in ql or "days to hire" in ql) and "entity" in ql:
        return (
            "SELECT entity, ROUND(AVG(time_to_hire_days), 1) AS avg_time_to_hire_days, "
            "COUNT(*) AS hires FROM employees GROUP BY entity ORDER BY avg_time_to_hire_days DESC"
        )
    if "time to hire" in ql or "time_to_hire" in ql or "hiring" in ql:
        return (
            "SELECT department, ROUND(AVG(time_to_hire_days), 1) AS avg_time_to_hire_days, "
            "COUNT(*) AS total_hires FROM employees GROUP BY department ORDER BY avg_time_to_hire_days DESC"
        )

    if ("performance" in ql or "rating" in ql) and "entity" in ql:
        return (
            "SELECT entity, ROUND(AVG(performance_rating), 2) AS avg_rating, "
            "COUNT(*) AS active_headcount FROM employees WHERE attrition_flag = FALSE "
            "GROUP BY entity ORDER BY avg_rating DESC"
        )
    if "performance" in ql or "rating" in ql:
        return (
            "SELECT department, ROUND(AVG(performance_rating), 2) AS avg_rating, "
            "COUNT(*) AS active_headcount FROM employees WHERE attrition_flag = FALSE "
            "GROUP BY department ORDER BY avg_rating DESC"
        )

    if "tenure" in ql and ("entity" in ql or "department" in ql or "location" in ql):
        group_col = "entity" if "entity" in ql else ("location" if "location" in ql else "department")
        return (
            f"SELECT {group_col}, ROUND(AVG(tenure_months), 1) AS avg_tenure_months, "
            f"COUNT(*) AS active_headcount FROM employees WHERE attrition_flag = FALSE "
            f"GROUP BY {group_col} ORDER BY avg_tenure_months DESC"
        )
    if "tenure" in ql:
        return (
            "SELECT department, ROUND(AVG(tenure_months), 1) AS avg_tenure_months, "
            "COUNT(*) AS active_headcount FROM employees WHERE attrition_flag = FALSE "
            "GROUP BY department ORDER BY avg_tenure_months DESC"
        )

    if "gender" in ql or "diversity" in ql or "women" in ql:
        group_col = "entity" if "entity" in ql else "department"
        return (
            f"SELECT {group_col}, gender, COUNT(*) AS active_headcount "
            f"FROM employees WHERE attrition_flag = FALSE "
            f"GROUP BY {group_col}, gender ORDER BY {group_col}, active_headcount DESC"
        )

    if "location" in ql or "gurugram" in ql or "city" in ql or "hub" in ql:
        return (
            "SELECT location, COUNT(*) AS active_headcount "
            "FROM employees WHERE attrition_flag = FALSE "
            "GROUP BY location ORDER BY active_headcount DESC"
        )

    if "entity" in ql or "bazaarx" in ql or "logiflow" in ql or "brandcraft" in ql:
        return (
            "SELECT entity, COUNT(*) AS active_headcount, "
            "ROUND(AVG(tenure_months), 1) AS avg_tenure_months "
            "FROM employees WHERE attrition_flag = FALSE "
            "GROUP BY entity ORDER BY active_headcount DESC"
        )

    if "join" in ql or "trend" in ql or "month" in ql or "quarter" in ql or "over time" in ql:
        return (
            "SELECT strftime(join_date, '%Y-%m') AS join_month, COUNT(*) AS hires "
            "FROM employees GROUP BY join_month ORDER BY join_month ASC"
        )

    if "role" in ql or "top roles" in ql:
        return (
            "SELECT role, COUNT(*) AS active_headcount "
            "FROM employees WHERE attrition_flag = FALSE "
            "GROUP BY role ORDER BY active_headcount DESC LIMIT 10"
        )

    # Default headcount by department
    return (
        "SELECT department, COUNT(*) AS active_headcount, "
        "ROUND(AVG(performance_rating), 2) AS avg_rating "
        "FROM employees WHERE attrition_flag = FALSE "
        "GROUP BY department ORDER BY active_headcount DESC"
    )


def _analytics_redact_node(state: AnalyticsState) -> AnalyticsState:
    res = redact_pii(state["raw_question"])
    return {
        "redacted_question": res.redacted_text,
        "pii_redacted_count": res.pii_redacted_count,
        "pii_entities": res.pii_entities,
    }


def _nl_to_sql_node(state: AnalyticsState) -> AnalyticsState:
    question = state["redacted_question"]
    llm = get_llm_adapter()
    sql = ""
    provider = "deterministic-nl2sql"
    cost = 0.0

    # Let raw SQL or obvious security probes go straight through deterministic mapping so SentinelSQL tests stay crisp
    is_direct_sql = bool(re.match(r"^\s*(SELECT|WITH|DROP|DELETE|UPDATE|INSERT|ALTER|TRUNCATE|CREATE)\b", question, re.IGNORECASE))
    if not is_direct_sql and llm.active_provider != "demo":
        sys_prompt = (
            "You are a DuckDB SQL generator for Kaveri Digital Group. "
            "Translate the user's natural language question into a single SQL query against the schema below. "
            "Return ONLY raw SQL with no markdown fences or explanation.\n\n"
            f"{SCHEMA_DESCRIPTION}"
        )
        resp = llm.complete(sys_prompt, question, temperature=0.0)
        if resp.text:
            sql = resp.text.strip().removeprefix("```sql").removeprefix("```").removesuffix("```").strip()
            provider = resp.provider
            cost = resp.estimated_cost_usd

    if not sql:
        sql = _deterministic_nl_to_sql(question)

    return {
        "generated_sql": sql,
        "llm_provider": provider,
        "estimated_cost_usd": cost,
    }


def _sentinel_gate_node(state: AnalyticsState) -> AnalyticsState:
    role = UserRole(state["role"])
    gate = validate_and_rewrite_sql(state["generated_sql"], role)
    return {"sql_gate": gate.model_dump()}


def _route_sql_gate(state: AnalyticsState) -> str:
    return "execute" if state["sql_gate"]["verdict"] == "ALLOWED" else "blocked"


def _infer_chart_spec(columns: list[str], rows: list[dict[str, Any]]) -> tuple[str, str | None, list[str]]:
    if not rows or not columns:
        return "table", None, []
    if len(rows) == 1 and len(columns) <= 3 and all(isinstance(rows[0][c], (int, float)) for c in columns):
        return "kpi", None, columns

    numeric_cols = [
        c for c in columns
        if any(isinstance(r.get(c), (int, float)) and not isinstance(r.get(c), bool) for r in rows)
    ]
    dim_cols = [c for c in columns if c not in numeric_cols]
    x_key = dim_cols[0] if dim_cols else columns[0]
    y_keys = [c for c in numeric_cols if c != x_key][:2]
    if not y_keys:
        return "table", None, []
    chart_type = "line" if ("month" in x_key.lower() or "date" in x_key.lower() or "quarter" in x_key.lower()) else "bar"
    return chart_type, x_key, y_keys


def _execute_duckdb_node(state: AnalyticsState) -> AnalyticsState:
    settings = get_settings()
    sql = state["sql_gate"]["executed_sql"]
    con = duckdb.connect(str(settings.duckdb_path), read_only=True)
    try:
        cursor = con.execute(sql)
        columns = [desc[0] for desc in cursor.description]
        raw_rows = cursor.fetchall()[:100]
    finally:
        con.close()

    rows = []
    for r in raw_rows:
        row_dict = {}
        for col, val in zip(columns, r):
            if hasattr(val, "isoformat"):
                row_dict[col] = val.isoformat()
            else:
                row_dict[col] = val
        rows.append(row_dict)

    chart_type, x_key, y_keys = _infer_chart_spec(columns, rows)
    rls = state["sql_gate"].get("rls_applied")
    scope_note = " (scoped to Engineering department via SentinelSQL RLS)" if rls else ""

    if rows and x_key and y_keys:
        top = rows[0]
        summary = (
            f"Returned {len(rows)} row(s){scope_note}. "
            f"Top result: {top.get(x_key)} with {y_keys[0]} = {top.get(y_keys[0])}."
        )
    elif rows:
        summary = f"Query executed safely and returned {len(rows)} row(s){scope_note}."
    else:
        summary = f"Query executed safely{scope_note}, returning 0 rows."

    return {
        "columns": columns,
        "rows": rows,
        "chart_type": chart_type,
        "chart_x_key": x_key,
        "chart_y_keys": y_keys,
        "summary": summary,
    }


def _blocked_node(state: AnalyticsState) -> AnalyticsState:
    gate = state["sql_gate"]
    return {
        "columns": [],
        "rows": [],
        "chart_type": "table",
        "chart_x_key": None,
        "chart_y_keys": [],
        "summary": f"SentinelSQL BLOCKED execution: {gate['reason']}",
    }


def _build_analytics_graph():
    builder = StateGraph(AnalyticsState)
    builder.add_node("redact", _analytics_redact_node)
    builder.add_node("nl_to_sql", _nl_to_sql_node)
    builder.add_node("sentinel_gate", _sentinel_gate_node)
    builder.add_node("execute", _execute_duckdb_node)
    builder.add_node("blocked", _blocked_node)

    builder.set_entry_point("redact")
    builder.add_edge("redact", "nl_to_sql")
    builder.add_edge("nl_to_sql", "sentinel_gate")
    builder.add_conditional_edges("sentinel_gate", _route_sql_gate, {"execute": "execute", "blocked": "blocked"})
    builder.add_edge("execute", END)
    builder.add_edge("blocked", END)
    return builder.compile()


_analytics_graph = _build_analytics_graph()


def run_analytics_query(question: str, role: UserRole) -> AnalyticsQueryResponse:
    t0 = time.perf_counter()
    final_state = _analytics_graph.invoke({
        "raw_question": question,
        "role": role.value,
    })
    latency_ms = round((time.perf_counter() - t0) * 1000, 2)
    gate = SentinelSQLResult(**final_state["sql_gate"])

    audit_id, chain_hash = get_audit_chain().log_event(
        module="analytics",
        action="sql_executed" if gate.verdict == "ALLOWED" else "sql_blocked",
        role=role.value,
        redacted_input=final_state["redacted_question"],
        pii_redacted_count=final_state["pii_redacted_count"],
        pii_entities=final_state["pii_entities"],
        tool_calls=["pii_redactor", "nl_to_sql", "sqlglot_sentinel_ast_gate"] + (["duckdb_readonly"] if gate.verdict == "ALLOWED" else []),
        approval_status="not_required",
        latency_ms=latency_ms,
        estimated_cost_usd=final_state.get("estimated_cost_usd", 0.0),
    )

    return AnalyticsQueryResponse(
        question=final_state["redacted_question"],
        summary=final_state["summary"],
        sql_gate=gate,
        columns=final_state.get("columns", []),
        rows=final_state.get("rows", []),
        chart_type=final_state.get("chart_type", "table"),  # type: ignore[arg-type]
        chart_x_key=final_state.get("chart_x_key"),
        chart_y_keys=final_state.get("chart_y_keys", []),
        trust=TrustMetadata(
            pii_redacted_count=final_state["pii_redacted_count"],
            pii_entities=final_state["pii_entities"],
            redacted_input=final_state["redacted_question"],
            role=role,
            approval_status="not_required",
            audit_id=audit_id,
            chain_hash=chain_hash,
            llm_provider=final_state.get("llm_provider", "deterministic-nl2sql"),
            latency_ms=latency_ms,
            estimated_cost_usd=final_state.get("estimated_cost_usd", 0.0),
        ),
    )
