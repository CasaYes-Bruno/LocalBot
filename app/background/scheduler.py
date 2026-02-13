from __future__ import annotations

from datetime import date

import structlog
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db_session
from app.services.ine_ingestion import INEIngestionService
from app.background.digest import DigestOrchestrator
from app.db import models

logger = structlog.get_logger(__name__)
settings = get_settings()


def start_scheduler() -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone=settings.scheduler.timezone)

    scheduler.add_job(
        lambda: _run_indicator_sync("0010042"),
        CronTrigger(day="1", hour=3),
        name="Median price sync",
    )
    scheduler.add_job(
        lambda: _run_indicator_sync("0011116"),
        CronTrigger(day="2", hour=3),
        name="Median rent sync",
    )
    scheduler.add_job(
        lambda: _run_indicator_sync("0010041"),
        CronTrigger(day="3", hour=3),
        name="Transactions sync",
    )

    scheduler.add_job(
        run_weekly_digests,
        CronTrigger(day_of_week="mon", hour=settings.scheduler.weekly_digest_hour, minute=settings.scheduler.weekly_digest_minute),
        name="Weekly digests",
    )

    scheduler.start()
    logger.info("scheduler_started")
    return scheduler


def _run_indicator_sync(indicator_code: str) -> None:
    with get_db_session() as session:
        service = INEIngestionService(session)
        service.ingest_indicator(indicator_code)
        _update_publication_schedule(session, indicator_code)


def _update_publication_schedule(session: Session, indicator_code: str) -> None:
    schedule_entries = (
        session.query(models.PublicationSchedule)
        .filter(models.PublicationSchedule.indicator_code == indicator_code)
        .all()
    )
    today = date.today()
    for entry in schedule_entries:
        if entry.release_date <= today:
            entry.status = models.PublicationStatusEnum.ingested.value


def run_weekly_digests() -> None:
    with get_db_session() as session:
        orchestrator = DigestOrchestrator(session)
        active_agents = session.query(models.Agent).filter(models.Agent.is_paused.is_(False)).all()
        for agent in active_agents:
            orchestrator.run_for_agent(agent, reference_week=date.today())
