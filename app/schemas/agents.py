from __future__ import annotations

import uuid
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class AgentBase(BaseModel):
    email: EmailStr
    locale_pref: Literal["pt", "en", "pt-en"] = Field(default="pt")
    primary_municipality_id: uuid.UUID
    secondary_municipality_ids: list[uuid.UUID] | None = None
    content_language: Literal["pt", "en", "pt-en"] = Field(default="pt")


class AgentCreate(AgentBase):
    is_paused: bool = False


class AgentResponse(AgentBase):
    id: uuid.UUID
    is_paused: bool

    class Config:
        from_attributes = True
