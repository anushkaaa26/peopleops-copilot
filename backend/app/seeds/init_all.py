"""Bootstrap all synthetic data assets idempotently."""
from __future__ import annotations

from app.seeds.seed_policies import seed_policies
from app.seeds.seed_db import seed_duckdb
from app.seeds.seed_resumes import seed_resumes_and_courses


def init_all_data(force: bool = False) -> None:
    seed_policies(force=force)
    seed_duckdb(force=force)
    seed_resumes_and_courses(force=force)
