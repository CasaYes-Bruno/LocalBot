from __future__ import annotations

from datetime import date

from app.db import models
from app.db.session import Base, engine, get_db_session


def create_all() -> None:
    Base.metadata.create_all(bind=engine)


def seed_core_data() -> None:
    with get_db_session() as session:
        _seed_indicators(session)
        _seed_publication_schedule(session)
        session.commit()


def _seed_indicators(session) -> None:
    indicators = {
        "0010042": "Median house price",
        "0011116": "Median rental value",
        "0010041": "Housing transactions",
    }
    for code, description in indicators.items():
        if not session.get(models.INEIndicator, code):
            session.add(
                models.INEIndicator(code=code, description=description, unit="EUR", cadence="quarterly")
            )


def _seed_publication_schedule(session) -> None:
    releases = [
        ("0010042", date(2026, 3, 23)),
        ("0011116", date(2026, 3, 27)),
        ("0010041", date(2026, 3, 25)),
    ]
    for code, release_date in releases:
        exists = (
            session.query(models.PublicationSchedule)
            .filter(
                models.PublicationSchedule.indicator_code == code,
                models.PublicationSchedule.release_date == release_date,
            )
            .first()
        )
        if not exists:
            session.add(models.PublicationSchedule(indicator_code=code, release_date=release_date))


if __name__ == "__main__":
    create_all()
    seed_core_data()
