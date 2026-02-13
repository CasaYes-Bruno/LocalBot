from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.deps import get_db, verify_api_key
from app.db import models

router = APIRouter(prefix="/ses", tags=["ses"], dependencies=[Depends(verify_api_key)])


@router.post("/events")
async def handle_ses_event(request: Request, db: Session = Depends(get_db)) -> dict:
    payload = await request.json()
    message_type = payload.get("notificationType")
    mail = payload.get("mail", {})
    message_id = mail.get("messageId")
    agent_email = mail.get("destination", [None])[0]

    agent = db.query(models.Agent).filter(models.Agent.email == agent_email).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    event_detail = {"raw": payload}
    if message_type == "Bounce":
        agent.is_paused = True
        db.add(models.InteractionEvent(agent_id=agent.id, event_type="bounce", metadata=event_detail))
    elif message_type == "Complaint":
        agent.is_paused = True
        db.add(models.InteractionEvent(agent_id=agent.id, event_type="complaint", metadata=event_detail))
    elif message_type == "Delivery":
        db.add(models.InteractionEvent(agent_id=agent.id, event_type="open", metadata=event_detail))
    elif message_type == "Click":
        db.add(models.InteractionEvent(agent_id=agent.id, event_type="click", metadata=event_detail))
    else:
        db.add(models.InteractionEvent(agent_id=agent.id, event_type="open", metadata=event_detail))

    return {"status": "ok", "message_id": message_id}
