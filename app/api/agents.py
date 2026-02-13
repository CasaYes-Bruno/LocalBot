from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, verify_api_key
from app.db import models
from app.schemas.agents import AgentCreate, AgentResponse

router = APIRouter(prefix="/agents", tags=["agents"], dependencies=[Depends(verify_api_key)])


@router.post("", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
def create_or_update_agent(payload: AgentCreate, db: Session = Depends(get_db)) -> AgentResponse:
    municipality = db.query(models.Municipality).filter(models.Municipality.id == payload.primary_municipality_id).first()
    if not municipality:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Primary municipality not found")

    agent = db.query(models.Agent).filter(models.Agent.email == payload.email).first()
    if agent:
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(agent, field, value)
    else:
        agent = models.Agent(**payload.model_dump())
        db.add(agent)

    db.flush()
    return AgentResponse.model_validate(agent, from_attributes=True)
