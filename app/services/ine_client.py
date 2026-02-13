from __future__ import annotations

import hashlib
from dataclasses import dataclass

import httpx
import structlog

from app.core.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()


@dataclass(slots=True)
class IndicatorPayload:
    indicator_code: str
    municipality_code: str
    value: float
    period_start: str
    period_end: str | None
    yoy_delta: float | None
    release_date: str
    raw_json: dict

    @property
    def payload_hash(self) -> str:
        return hashlib.sha256(str(self.raw_json).encode()).hexdigest()


class INEClient:
    def __init__(self) -> None:
        self._client = httpx.Client(base_url=settings.ine.base_url, timeout=settings.ine.request_timeout_seconds)

    def fetch_indicator(self, indicator_code: str) -> list[IndicatorPayload]:
        logger.info("ine_fetch_start", indicator_code=indicator_code)
        response = self._client.get(
            "/dados", params={"indicator": indicator_code, "filter": "municipality", "lang": "PT"}
        )
        response.raise_for_status()
        data = response.json()
        payloads: list[IndicatorPayload] = []
        for row in data:
            payloads.append(
                IndicatorPayload(
                    indicator_code=indicator_code,
                    municipality_code=row.get("municipality") or row.get("concelho"),
                    value=float(row["value"]),
                    period_start=row.get("period") or row.get("period_start"),
                    period_end=row.get("period_end"),
                    yoy_delta=float(row.get("yoy", 0.0)) if row.get("yoy") is not None else None,
                    release_date=row.get("release_date"),
                    raw_json=row,
                )
            )
        logger.info("ine_fetch_complete", indicator_code=indicator_code, count=len(payloads))
        return payloads
