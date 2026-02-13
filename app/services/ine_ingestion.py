from __future__ import annotations

from datetime import date

import structlog
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db import models
from app.services.ine_client import INEClient, IndicatorPayload

logger = structlog.get_logger(__name__)
settings = get_settings()


class INEIngestionService:
    def __init__(self, db: Session, client: INEClient | None = None) -> None:
        self.db = db
        self.client = client or INEClient()

    def ingest_indicator(self, indicator_code: str) -> None:
        indicator = self.db.get(models.INEIndicator, indicator_code)
        if not indicator:
            raise ValueError(f"Indicator {indicator_code} missing from metadata")

        payloads = self.client.fetch_indicator(indicator_code)
        municipal_by_code = {
            municipality.ine_code: municipality
            for municipality in self.db.execute(select(models.Municipality)).scalars().all()
        }

        for payload in payloads:
            municipality = municipal_by_code.get(payload.municipality_code)
            if not municipality:
                continue

            record = (
                self.db.query(models.IndicatorValue)
                .filter(
                    models.IndicatorValue.indicator_code == indicator_code,
                    models.IndicatorValue.municipality_id == municipality.id,
                    models.IndicatorValue.period_start == self._parse_date(payload.period_start),
                )
                .first()
            )
            attributes = {
                "indicator_code": indicator_code,
                "municipality_id": municipality.id,
                "period_start": self._parse_date(payload.period_start),
                "period_end": self._parse_optional_date(payload.period_end),
                "value": payload.value,
                "yoy_delta": payload.yoy_delta,
                "source_release_date": self._parse_date(payload.release_date),
                "raw_payload_hash": payload.payload_hash,
            }
            if record:
                for field, value in attributes.items():
                    setattr(record, field, value)
            else:
                self.db.add(models.IndicatorValue(**attributes))

        logger.info("ine_ingest_complete", indicator_code=indicator_code, rows=len(payloads))

    @staticmethod
    def _parse_date(value: str | date | None) -> date:
        if value is None:
            raise ValueError("Date missing in INE payload")
        if isinstance(value, date):
            return value
        return date.fromisoformat(value)

    @staticmethod
    def _parse_optional_date(value: str | date | None) -> date | None:
        if not value:
            return None
        if isinstance(value, date):
            return value
        return date.fromisoformat(value)
