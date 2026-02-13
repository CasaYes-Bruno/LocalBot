from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db_session

settings = get_settings()


def get_db() -> Session:
    with get_db_session() as session:
        yield session


def verify_api_key(x_internal_token: str = Header(..., alias=settings.api_key_header)) -> None:
    if x_internal_token != settings.api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
