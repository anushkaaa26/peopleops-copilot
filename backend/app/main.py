"""PeopleOps Copilot FastAPI Entrypoint."""
from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.core.llm_adapter import get_llm_adapter
from app.core.retriever import get_policy_retriever
from app.routers import analytics, ask_hr, audit, evals, hire, onboard, telegram_bot
from app.seeds.init_all import init_all_data


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_all_data(force=False)
    get_policy_retriever()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="PeopleOps Copilot API",
        description="AI HR & Employee Lifecycle Workbench for Kaveri Digital Group (BazaarX, LogiFlow, BrandCraft)",
        version="1.0.0",
        lifespan=lifespan,
    )

    origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins if "*" not in origins else ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(ask_hr.router)
    app.include_router(hire.router)
    app.include_router(onboard.router)
    app.include_router(analytics.router)
    app.include_router(audit.router)
    app.include_router(evals.router)
    app.include_router(telegram_bot.router)

    @app.get("/health")
    def health_check() -> dict:
        retriever = get_policy_retriever()
        llm = get_llm_adapter()
        return {
            "status": "ok",
            "company": settings.company_name,
            "entities": ["BazaarX", "LogiFlow", "BrandCraft"],
            "llm_provider": llm.active_provider,
            "retrieval_backend": retriever.backend_mode,
            "policy_chunks_indexed": len(retriever.chunks),
        }

    return app


app = create_app()
