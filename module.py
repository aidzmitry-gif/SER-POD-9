"""Модуль Service (Сервис и поддержка) — реализация ModuleContract."""
from __future__ import annotations

from core.runtime.contract import ModuleContract, Widget
from core.runtime.core import Core
from modules.service import routes


async def on_deal_won_create_request(payload: dict, ctx) -> None:
    """Сделка выиграна → создать онбординговую заявку поддержки (идемпотентно по deal_id)."""
    if ctx is None:
        return
    deal_id = payload.get("deal_id")
    if not deal_id:
        return
    from sqlalchemy import select

    from modules.service.models import ServiceRequest

    existing = (
        await ctx.session.execute(select(ServiceRequest).where(ServiceRequest.deal_id == deal_id))
    ).scalars().first()
    if existing:
        return
    number = payload.get("number", "")
    counterparty = payload.get("counterparty", "")
    req = ServiceRequest(
        deal_id=deal_id,
        title=f"Онбординг: сделка {number}",
        description=f"Автозаявка по выигранной сделке {number}. Контрагент: {counterparty}.",
        status="new",
        priority="normal",
    )
    ctx.session.add(req)


class ServiceModule(ModuleContract):
    name = "service"
    version = "0.1.0"
    api_prefix = "/service"

    def register(self, core: Core) -> None:
        core.include_router(routes.router, prefix=self.api_prefix)
        core.register_widget(Widget("service", "Сервис и поддержка", source="service.tickets"))
        core.subscribe("sales.deal.won", on_deal_won_create_request)


def get_module() -> ModuleContract:
    return ServiceModule()
