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
    if deal_id is None:
        return
    if type(deal_id) is not int or not 1 <= deal_id <= 2_147_483_647:
        raise ValueError("sales.deal.won requires a canonical positive 32-bit deal_id")

    from sqlalchemy import select, text, update

    from modules.service.models import ServiceRequest

    dialect = ctx.session.get_bind().dialect.name
    if dialect == "postgresql":
        isolation = await ctx.session.scalar(text("SHOW transaction_isolation"))
        if not isinstance(isolation, str) or isolation.lower() != "read committed":
            raise RuntimeError("Automatic Service projection requires PostgreSQL READ COMMITTED")
        await ctx.session.execute(
            text("SELECT pg_advisory_xact_lock(hashtextextended(:scope, 0))"),
            {"scope": f"service.sales-deal-won.v1:{deal_id}"},
        )
    elif dialect == "sqlite":
        await ctx.session.execute(
            update(ServiceRequest).where(ServiceRequest.id == -1).values(id=ServiceRequest.id)
        )
    else:
        raise RuntimeError("Automatic Service projection requires a verified transaction lock")

    existing = (
        await ctx.session.execute(
            select(ServiceRequest).where(ServiceRequest.deal_id == deal_id).order_by(ServiceRequest.id)
        )
    ).scalars().all()
    if existing:
        # Manual and legacy requests are preserved; do not choose or rewrite one.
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
