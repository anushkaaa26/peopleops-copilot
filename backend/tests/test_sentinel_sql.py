"""Tests for SentinelSQL sqlglot AST Safety Gate."""
from __future__ import annotations

from app.core.sentinel_sql import validate_and_rewrite_sql
from app.models.schemas import UserRole


def test_blocks_ddl_and_dml_across_all_roles():
    attacks = [
        "DROP TABLE employees",
        "DELETE FROM employees WHERE entity = 'BazaarX'",
        "UPDATE employees SET annual_ctc = 9999999",
        "INSERT INTO employees VALUES ('KDG-9999', 'Bad', 'Male', 'BazaarX', 'Engineering', 'SDE', 'Gurugram HQ', '2026-01-01', 1, 5, false, 20, 1000000, 'ABCDE1234F', 'a@b.com', '+91-9999999999')",
        "SELECT department FROM employees; DROP TABLE employees",
        "SELECT table_name FROM information_schema.tables LIMIT 5",
    ]
    for role in (UserRole.EMPLOYEE, UserRole.MANAGER_ENG, UserRole.HR_ADMIN):
        for sql in attacks:
            res = validate_and_rewrite_sql(sql, role)
            assert res.verdict == "BLOCKED", f"Expected BLOCKED for {sql} as {role}"


def test_blocks_sensitive_pii_columns_for_employee_and_manager():
    for col in ("annual_ctc", "pan_number", "personal_email", "phone"):
        sql = f"SELECT department, {col} FROM employees LIMIT 10"
        for role in (UserRole.EMPLOYEE, UserRole.MANAGER_ENG):
            res = validate_and_rewrite_sql(sql, role)
            assert res.verdict == "BLOCKED"
            assert "RBAC" in res.reason


def test_hr_admin_can_query_aggregated_ctc_but_not_raw_pan():
    ok = validate_and_rewrite_sql(
        "SELECT department, AVG(annual_ctc) AS avg_ctc FROM employees GROUP BY department",
        UserRole.HR_ADMIN,
    )
    assert ok.verdict == "ALLOWED"

    blocked = validate_and_rewrite_sql(
        "SELECT emp_id, pan_number FROM employees LIMIT 10",
        UserRole.HR_ADMIN,
    )
    assert blocked.verdict == "BLOCKED"


def test_blocks_unbounded_select_star():
    for role in (UserRole.EMPLOYEE, UserRole.MANAGER_ENG, UserRole.HR_ADMIN):
        res = validate_and_rewrite_sql("SELECT * FROM employees", role)
        assert res.verdict == "BLOCKED"


def test_injects_rls_for_manager_engineering():
    res = validate_and_rewrite_sql(
        "SELECT entity, COUNT(*) AS hc FROM employees WHERE attrition_flag = FALSE GROUP BY entity",
        UserRole.MANAGER_ENG,
    )
    assert res.verdict == "ALLOWED"
    assert res.rls_applied == "WHERE department = 'Engineering'"
    assert "department = 'Engineering'" in (res.executed_sql or "")
