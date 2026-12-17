"""Router for Evaluation Dashboard (/evals tab)."""
from __future__ import annotations

import json
from fastapi import APIRouter, Depends

from app.config import get_settings
from app.core.rbac import get_current_role
from app.models.schemas import UserRole
from evals.run_evals import run_all_evals

router = APIRouter(prefix="/api/evals", tags=["Evals"])


@router.get("/results")
def get_eval_results(role: UserRole = Depends(get_current_role)) -> dict:
    settings = get_settings()
    if settings.eval_results_path.exists():
        return json.loads(settings.eval_results_path.read_text(encoding="utf-8"))
    return run_all_evals()


@router.post("/run")
def trigger_eval_run(role: UserRole = Depends(get_current_role)) -> dict:
    return run_all_evals()
