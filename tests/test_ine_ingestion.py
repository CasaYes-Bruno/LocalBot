from datetime import date

from app.db import models
from app.db.bootstrap import create_all, seed_core_data
from app.db.session import SessionLocal
from app.services.ine_client import IndicatorPayload
from app.services.ine_ingestion import INEIngestionService


class DummyINEClient:
    def fetch_indicator(self, indicator_code: str):  # noqa: D401
        return [
            IndicatorPayload(
                indicator_code=indicator_code,
                municipality_code="1106",
                value=5000.0,
                period_start="2020-12-31",
                period_end=None,
                yoy_delta=5.0,
                release_date="2021-03-23",
                raw_json={"dummy": True},
            ),
            IndicatorPayload(
                indicator_code=indicator_code,
                municipality_code="1106",
                value=5200.0,
                period_start="2024-12-31",
                period_end=None,
                yoy_delta=8.0,
                release_date="2025-03-23",
                raw_json={"dummy": True},
            ),
        ]


def setup_module(module):
    create_all()
    seed_core_data()


def test_ingest_indicator_applies_start_date_filter():
    with SessionLocal() as session:
        municipality = models.Municipality(
            name_pt="Lisboa",
            name_en="Lisbon",
            ine_code="1106",
            region="Lisboa",
            is_priority=True,
        )
        session.add(municipality)
        session.commit()

        service = INEIngestionService(session, client=DummyINEClient())
        service.ingest_indicator("0010042", start_date=date(2023, 1, 1))

        values = session.query(models.IndicatorValue).all()
        assert len(values) == 1
        assert float(values[0].value) == 5200.0
