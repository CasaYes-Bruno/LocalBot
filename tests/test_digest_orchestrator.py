from datetime import date

from app.background.digest import DigestOrchestrator
from app.db import models
from app.db.bootstrap import create_all, seed_core_data
from app.db.session import SessionLocal


def setup_module(module):
    create_all()
    seed_core_data()


def test_digest_orchestrator_sends_email():
    with SessionLocal() as session:
        municipality = models.Municipality(
            name_pt="Lisboa",
            name_en="Lisbon",
            ine_code="1106",
            region="Lisboa",
            is_priority=True,
        )
        session.add(municipality)
        session.flush()

        indicator_value = models.IndicatorValue(
            indicator_code="0010042",
            municipality_id=municipality.id,
            period_start=date(2025, 12, 31),
            value=5200.0,
            yoy_delta=12.0,
            source_release_date=date(2026, 3, 23),
            raw_payload_hash="demo",
        )
        session.add(indicator_value)

        agent = models.Agent(
            email="agent@example.com",
            locale_pref="pt",
            primary_municipality_id=municipality.id,
            content_language="pt",
        )
        session.add(agent)
        session.commit()

        orchestrator = DigestOrchestrator(session)
        digest_run = orchestrator.run_for_agent(agent, reference_week=date(2026, 3, 23))
        assert digest_run.status == models.DigestStatusEnum.sent.value
        assert digest_run.ses_message_id is not None
