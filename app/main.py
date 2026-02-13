from __future__ import annotations

from fastapi import FastAPI

from app.api import agents, digests, health, ses
from app.background.scheduler import start_scheduler
from app.core.logging_config import configure_logging

configure_logging()

app = FastAPI(title="Local Authority Bot")
app.include_router(health.router)
app.include_router(agents.router)
app.include_router(digests.router)
app.include_router(ses.router)


@app.on_event("startup")
async def startup_event() -> None:
    app.state.scheduler = start_scheduler()


@app.on_event("shutdown")
async def shutdown_event() -> None:
    scheduler = getattr(app.state, "scheduler", None)
    if scheduler:
        scheduler.shutdown(wait=False)
