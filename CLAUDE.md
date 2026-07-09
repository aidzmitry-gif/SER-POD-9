# Модуль service — контекст для Claude

**Тип:** git submodule → SER-POD-9 (правка = коммит в этот репозиторий)
**API-префикс:** `/service`
**Схема БД:** `service`
**Статус:** заглушка-каркас

## Назначение
Сервис и поддержка (постпродажное обслуживание). Учёт обращений клиентов в поддержку
(тикетов): клиент, тема, тело, статус. Реализован минимальный CRUD-каркас — список и
создание обращений. Бизнес-логики, событий и workflow пока нет.

## Файлы
- `module.py` — `ServiceModule(ModuleContract)`, фабрика `get_module()`; `name="service"`, `version="0.1.0"`, `api_prefix="/service"`.
- `models.py` — ORM-модель `Ticket` (схема `service`).
- `routes.py` — `APIRouter` (tags=`["service"]`), эндпоинты тикетов.
- `schemas.py` — Pydantic-схемы `TicketCreate`, `TicketOut`.
- `__init__.py` — пакет модуля.

## Что регистрирует в ядре (register())
- **Роуты**: `core.include_router(routes.router, prefix="/service")`.
- **Widget**: `core.register_widget(Widget("service", "Сервис и поддержка", source="service.tickets"))`.
- Подписок, workflow, permissions, ролей, telegram — нет.

## Модель данных (таблицы схемы)
- `service.ticket` (`Ticket`): `id` (PK), `customer` (str 255), `subject` (str 255),
  `body` (Text, default `""`), `status` (str 32, default `"open"`),
  `created_at` (DateTime, server_default `now()`). Связей с другими таблицами нет.

## API-эндпоинты (ключевые)
- `GET /service/tickets` — список обращений (сортировка по `id` desc), `response_model=list[TicketOut]`.
- `POST /service/tickets` — создать обращение (`status_code=201`), `response_model=TicketOut`.

## Подводные камни / детали
- `create_ticket` коммитит сессию сам (`session.commit()` + `refresh`) — отступление от
  общего паттерна «репозиторий/роут не коммитит, границей владеет вызывающий код».
- `TicketOut` не отдаёт поля `body` и `created_at` (только `id`, `customer`, `subject`, `status`).
- Каркас: нет `event_bus.emit`, подписок, workflow, ролей, permissions; не используется
  `core/db/repository.py` (запросы напрямую через `select`).