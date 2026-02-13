from app.db import models
from app.db.bootstrap import create_all, seed_core_data
from app.db.session import SessionLocal


def test_seed_core_data_creates_integrity():
    create_all()
    seed_core_data()

    with SessionLocal() as session:
        indicator = session.get(models.INEIndicator, "0010042")
        assert indicator is not None
        schedule = (
            session.query(models.PublicationSchedule)
            .filter(models.PublicationSchedule.indicator_code == "0010042")
            .first()
        )
        assert schedule is not None
