"""Pydantic-схемы модуля Service."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TicketCreate(BaseModel):
    customer: str
    subject: str
    body: str = ""
    status: str = "open"


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer: str
    subject: str
    status: str


class ServiceRequestCreate(BaseModel):
    counterparty_id: int | None = None
    deal_id: int | None = None
    title: str
    description: str = ""
    priority: str = "normal"


class ServiceRequestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    counterparty_id: int | None
    deal_id: int | None
    title: str
    description: str
    status: str
    priority: str
    created_at: datetime


class ServiceRequestPatch(BaseModel):
    status: str | None = None
    priority: str | None = None
