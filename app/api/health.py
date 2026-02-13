from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.db import models

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
def read_health(db: Session = Depends(get_db)) -> dict:
    latest_value = db.execute(select(func.max(models.IndicatorValue.created_at))).scalar()
    latest_digest = db.execute(select(func.max(models.WeeklyDigestRun.created_at))).scalar()
    now = datetime.utcnow()
    return {
        "status": "ok",
        "now": now.isoformat(),
        "latest_indicator_ingest_at": latest_value.isoformat() if latest_value else None,
        "latest_digest_created_at": latest_digest.isoformat() if latest_digest else None,
    }
