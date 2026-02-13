from datetime import date

from freezegun import freeze_time

from app.scripts import backfill


class DummyService:
    def __init__(self, session):
        self.session = session
        self.calls = []

    def ingest_indicator(self, indicator_code: str, start_date: date | None = None, end_date: date | None = None) -> None:
        self.calls.append((indicator_code, start_date, end_date))


class DummyContext:
    def __enter__(self):
        return "session"

    def __exit__(self, exc_type, exc, tb):  # noqa: D401
        return False


@freeze_time("2026-02-13")
def test_run_backfill_uses_year_parameter(monkeypatch):
    service = DummyService("session")

    def fake_session():
        return DummyContext()

    def fake_service(session):  # noqa: D401
        return service

    monkeypatch.setattr(backfill, "get_db_session", fake_session)
    monkeypatch.setattr(backfill, "INEIngestionService", fake_service)

    backfill.run_backfill(years=5, indicators=["0010042"])

    assert len(service.calls) == 1
    indicator_code, start_date, _ = service.calls[0]
    assert indicator_code == "0010042"
    assert start_date == date(2021, 2, 13)
