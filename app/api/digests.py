import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, verify_api_key
from app.background.digest import DigestOrchestrator
from app.core.config import get_settings
from app.db import models

router = APIRouter(prefix="/digests", tags=["digests"], dependencies=[Depends(verify_api_key)])
settings = get_settings()


@router.post("/trigger/{agent_id}")
def trigger_manual_digest(agent_id: uuid.UUID, reference_week: date | None = None, db: Session = Depends(get_db)) -> dict:
    agent = db.query(models.Agent).filter(models.Agent.id == agent_id, models.Agent.is_paused.is_(False)).first()
    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found or paused")

    orchestrator = DigestOrchestrator(db)
    run = orchestrator.run_for_agent(agent, reference_week or date.today())
    return {"digest_run_id": str(run.id), "status": run.status}
