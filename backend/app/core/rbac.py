"""Role-Based Access Control (RBAC) definitions and FastAPI dependencies."""
from __future__ import annotations

from fastapi import Header, HTTPException, status
from app.models.schemas import UserRole


ROLE_PERMISSIONS: dict[UserRole, set[str]] = {
    UserRole.EMPLOYEE: {
        "ask_hr:query",
        "ask_hr:escalate",
        "onboard:view_catalog",
        "analytics:query_aggregate",
        "audit:read",
        "evals:read",
    },
    UserRole.MANAGER_ENG: {
        "ask_hr:query",
        "ask_hr:escalate",
        "hire:view",
        "hire:screen",
        "hire:bias_audit",
        "hire:approve",
        "onboard:view_catalog",
        "onboard:generate",
        "analytics:query_department",
        "audit:read",
        "evals:read",
    },
    UserRole.HR_ADMIN: {
        "ask_hr:query",
        "ask_hr:escalate",
        "ask_hr:simulate_update",
        "ask_hr:approve_ticket",
        "hire:view",
        "hire:screen",
        "hire:bias_audit",
        "hire:approve",
        "onboard:view_catalog",
        "onboard:generate",
        "onboard:approve",
        "analytics:query_all",
        "audit:read",
        "audit:verify",
        "evals:read",
        "evals:run",
    },
}


def parse_user_role(raw_role: str | None) -> UserRole:
    if not raw_role:
        return UserRole.EMPLOYEE
    normalized = raw_role.strip().lower()
    mapping = {
        "employee": UserRole.EMPLOYEE,
        "manager - engineering": UserRole.MANAGER_ENG,
        "manager": UserRole.MANAGER_ENG,
        "manager_eng": UserRole.MANAGER_ENG,
        "hr admin": UserRole.HR_ADMIN,
        "hr_admin": UserRole.HR_ADMIN,
        "hr": UserRole.HR_ADMIN,
    }
    return mapping.get(normalized, UserRole.EMPLOYEE)


def get_current_role(x_user_role: str | None = Header(default="Employee", alias="X-User-Role")) -> UserRole:
    return parse_user_role(x_user_role)


def has_permission(role: UserRole, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, set())


def require_permission(role: UserRole, permission: str, action_label: str = "this action") -> None:
    if not has_permission(role, permission):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                f"RBAC Denied: Role '{role.value}' does not have permission '{permission}' "
                f"to perform {action_label}. Switch role in the top navbar to elevate privileges."
            ),
        )
