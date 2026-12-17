"""Router for Tamper-Evident Hash-Chained Audit Ledger."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.core.audit_chain import get_audit_chain
from app.core.rbac import get_current_role
from app.models.schemas import AuditEntry, AuditVerifyResponse, UserRole

router = APIRouter(prefix="/api/audit", tags=["Audit Log"])


@router.get("", response_model=list[AuditEntry])
def list_audit_entries(
    limit: int = Query(default=100, ge=1, le=500),
    module: str | None = Query(default=None),
    role: UserRole = Depends(get_current_role),
) -> list[AuditEntry]:
    return get_audit_chain().list_entries(limit=limit, module=module)


@router.get("/verify", response_model=AuditVerifyResponse)
def verify_audit_chain(role: UserRole = Depends(get_current_role)) -> AuditVerifyResponse:
    return get_audit_chain().verify_integrity()
