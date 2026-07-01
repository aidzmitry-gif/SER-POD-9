"""HTTP-API модуля Service. Монтируется под префиксом ``/service``."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.runtime.deps import get_session
from modules.service.models import ServiceRequest, Ticket
from modules.service.schemas import (
    ServiceRequestCreate,
    ServiceRequestOut,
    ServiceRequestPatch,
    TicketCreate,
    TicketOut,
)

router = APIRouter(tags=["service"])


@router.get("/tickets", response_model=list[TicketOut])
async def list_tickets(session: AsyncSession = Depends(get_session)):
    """Обращения в поддержку."""
    return (await session.execute(select(Ticket).order_by(Ticket.id.desc()))).scalars().all()


@router.post("/tickets", response_model=TicketOut, status_code=201)
async def create_ticket(payload: TicketCreate, session: AsyncSession = Depends(get_session)):
    """Создать обращение."""
    obj = Ticket(**payload.model_dump())
    session.add(obj)
    await session.commit()
    await session.refresh(obj)
    return obj


@router.get("/requests", response_model=list[ServiceRequestOut])
async def list_requests(status: str | None = None, session: AsyncSession = Depends(get_session)):
    """Список заявок на обслуживание (фильтр по status)."""
    q = select(ServiceRequest).order_by(ServiceRequest.id.desc())
    if status is not None:
        q = q.where(ServiceRequest.status == status)
    return (await session.execute(q)).scalars().all()


@router.post("/requests", response_model=ServiceRequestOut, status_code=201)
async def create_request(payload: ServiceRequestCreate, session: AsyncSession = Depends(get_session)):
    """Создать заявку на обслуживание."""
    obj = ServiceRequest(**payload.model_dump())
    session.add(obj)
    await session.commit()
    await session.refresh(obj)
    return obj


@router.get("/requests/{request_id}", response_model=ServiceRequestOut)
async def get_request(request_id: int, session: AsyncSession = Depends(get_session)):
    """Одна заявка по id."""
    obj = (
        await session.execute(select(ServiceRequest).where(ServiceRequest.id == request_id))
    ).scalars().first()
    if obj is None:
        raise HTTPException(status_code=404, detail="ServiceRequest not found")
    return obj


@router.patch("/requests/{request_id}", response_model=ServiceRequestOut)
async def patch_request(
    request_id: int, payload: ServiceRequestPatch, session: AsyncSession = Depends(get_session)
):
    """Обновить статус/приоритет заявки."""
    obj = (
        await session.execute(select(ServiceRequest).where(ServiceRequest.id == request_id))
    ).scalars().first()
    if obj is None:
        raise HTTPException(status_code=404, detail="ServiceRequest not found")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(obj, field, value)
    await session.commit()
    await session.refresh(obj)
    return obj
