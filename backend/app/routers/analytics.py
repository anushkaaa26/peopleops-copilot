"""Router for Module 4: Ask the Data (People Analytics + SentinelSQL AST Gate)."""
from __future__ import annotations

import duckdb
from fastapi import APIRouter, Depends

from app.agents.analytics_graph import run_analytics_query
from app.config import get_settings
from app.core.rbac import get_current_role
from app.models.schemas import AnalyticsQueryRequest, AnalyticsQueryResponse, UserRole

router = APIRouter(prefix="/api/analytics", tags=["People Analytics"])


@router.post("/query", response_model=AnalyticsQueryResponse)
def analytics_query(
    payload: AnalyticsQueryRequest,
    role: UserRole = Depends(get_current_role),
) -> AnalyticsQueryResponse:
    return run_analytics_query(payload.question, role=role)


@router.get("/overview")
def analytics_overview(role: UserRole = Depends(get_current_role)) -> dict:
    settings = get_settings()
    con = duckdb.connect(str(settings.duckdb_path), read_only=True)
    try:
        where_clause = "WHERE department = 'Engineering'" if role == UserRole.MANAGER_ENG else ""
        and_clause = "AND department = 'Engineering'" if role == UserRole.MANAGER_ENG else ""

        total_rows = con.execute(f"SELECT COUNT(*) FROM employees {where_clause}").fetchone()[0]
        active_count = con.execute(
            f"SELECT COUNT(*) FROM employees WHERE attrition_flag = FALSE {and_clause}"
        ).fetchone()[0]
        attrition_rate = con.execute(
            f"SELECT ROUND(100.0 * AVG(CASE WHEN attrition_flag THEN 1 ELSE 0 END), 1) FROM employees {where_clause}"
        ).fetchone()[0]
        avg_tth = con.execute(
            f"SELECT ROUND(AVG(time_to_hire_days), 1) FROM employees {where_clause}"
        ).fetchone()[0]
        avg_tenure = con.execute(
            f"SELECT ROUND(AVG(tenure_months), 1) FROM employees WHERE attrition_flag = FALSE {and_clause}"
        ).fetchone()[0]

        dept_rows = con.execute(
            f"""
            SELECT department,
                   COUNT(*) FILTER (WHERE NOT attrition_flag) AS active_headcount,
                   ROUND(100.0 * AVG(CASE WHEN attrition_flag THEN 1 ELSE 0 END), 1) AS attrition_rate_pct
            FROM employees
            {where_clause}
            GROUP BY department
            ORDER BY active_headcount DESC
            """
        ).fetchall()
    finally:
        con.close()

    return {
        "role_scope": "Engineering Only (RLS)" if role == UserRole.MANAGER_ENG else "All Kaveri Digital Group",
        "total_records": total_rows,
        "active_headcount": active_count,
        "attrition_rate_pct": attrition_rate,
        "avg_time_to_hire_days": avg_tth,
        "avg_tenure_months": avg_tenure,
        "department_breakdown": [
            {"department": r[0], "active_headcount": r[1], "attrition_rate_pct": r[2]}
            for r in dept_rows
        ],
    }
