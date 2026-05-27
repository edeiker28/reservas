# Reservas SaaS — Backend MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir el backend completo del SaaS de reservas: API REST multi-tenant con FastAPI, PostgreSQL (con RLS), Redis, autenticación JWT, motor de disponibilidad, reservas con bloqueo anti-doble-booking, y notificaciones por email.

**Architecture:** Modular monolith con FastAPI. Cada módulo (auth, tenants, bookings, availability, notifications) tiene su propio router y servicio. Multi-tenancy via PostgreSQL Row Level Security — el `tenant_id` se inyecta en cada conexión y la BD aísla los datos automáticamente. Las tareas async (emails) van por Celery + Redis.

**Tech Stack:** Python 3.12, FastAPI 0.115, SQLAlchemy 2.0 async, Alembic, PostgreSQL 16, Redis 7, Celery 5, python-jose, passlib[bcrypt], slowapi, resend, pytest, pytest-asyncio, httpx

---

## File Map

| Archivo | Responsabilidad |
|---------|----------------|
| `docker-compose.yml` | Orquesta api, db, redis, worker, minio |
| `backend/Dockerfile` | Imagen de la API |
| `backend/requirements.txt` | Dependencias Python |
| `backend/.env.example` | Variables de entorno documentadas |
| `backend/alembic.ini` | Config de migraciones |
| `backend/alembic/env.py` | Entorno Alembic con async engine |
| `backend/app/main.py` | FastAPI app, middlewares, router |
| `backend/app/core/config.py` | Settings via pydantic-settings |
| `backend/app/core/database.py` | Async engine, session factory, RLS helper |
| `backend/app/core/security.py` | JWT access/refresh tokens, bcrypt |
| `backend/app/core/dependencies.py` | FastAPI deps: get_db, get_current_user, get_tenant |
| `backend/app/models/base.py` | Base SQLAlchemy con id UUID + timestamps |
| `backend/app/models/tenant.py` | Modelo Tenant |
| `backend/app/models/user.py` | Modelo User (admin del negocio) |
| `backend/app/models/service.py` | Modelo Service |
| `backend/app/models/staff.py` | Modelo StaffMember |
| `backend/app/models/availability.py` | AvailabilityRule + AvailabilityException |
| `backend/app/models/booking.py` | Booking + BookingStatusLog |
| `backend/app/models/notification.py` | NotificationLog |
| `backend/app/schemas/auth.py` | Pydantic schemas de auth |
| `backend/app/schemas/tenant.py` | Pydantic schemas de tenant |
| `backend/app/schemas/service.py` | Pydantic schemas de service |
| `backend/app/schemas/staff.py` | Pydantic schemas de staff |
| `backend/app/schemas/availability.py` | Pydantic schemas de availability |
| `backend/app/schemas/booking.py` | Pydantic schemas de booking |
| `backend/app/api/v1/router.py` | Agrega todos los routers bajo /api/v1 |
| `backend/app/api/v1/auth.py` | POST /auth/register, /auth/login, /auth/refresh |
| `backend/app/api/v1/admin/services.py` | CRUD /admin/services |
| `backend/app/api/v1/admin/staff.py` | CRUD /admin/staff |
| `backend/app/api/v1/admin/availability.py` | CRUD /admin/availability |
| `backend/app/api/v1/admin/bookings.py` | GET/PATCH /admin/bookings |
| `backend/app/api/v1/admin/dashboard.py` | GET /admin/dashboard/stats |
| `backend/app/api/v1/public/slots.py` | GET /public/{slug}/slots |
| `backend/app/api/v1/public/booking.py` | POST /public/{slug}/bookings |
| `backend/app/modules/availability/engine.py` | AvailabilityService: calcula slots libres |
| `backend/app/modules/notifications/email.py` | Envío de emails via Resend API |
| `backend/app/workers/celery_app.py` | Instancia Celery |
| `backend/app/workers/tasks.py` | Task: send_booking_confirmation |
| `backend/tests/conftest.py` | pytest fixtures: app, async client, db, tenant, user |
| `backend/tests/test_auth.py` | Tests de register y login |
| `backend/tests/test_services.py` | Tests de CRUD de servicios |
| `backend/tests/test_staff.py` | Tests de CRUD de staff |
| `backend/tests/test_availability.py` | Tests del motor de disponibilidad |
| `backend/tests/test_bookings.py` | Tests de creación de reservas y concurrencia |
| `backend/tests/test_dashboard.py` | Tests de stats |

---

## Task 1: Estructura de proyecto y Docker

**Files:**
- Create: `docker-compose.yml`
- Create: `backend/Dockerfile`
- Create: `backend/requirements.txt`
- Create: `backend/.env.example`

- [ ] **Step 1: Crear `docker-compose.yml`**

```yaml
# docker-compose.yml
services:
  api:
    build: ./backend
    ports:
      - "8000:8000"
    env_file: ./backend/.env
    volumes:
      - ./backend:/app
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  worker:
    build: ./backend
    env_file: ./backend/.env
    volumes:
      - ./backend:/app
    depends_on:
      - redis
      - db
    command: celery -A app.workers.celery_app worker --loglevel=info

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: reservas
      POSTGRES_USER: reservas
      POSTGRES_PASSWORD: reservas
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U reservas"]
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 5s
      retries: 5

  minio:
    image: minio/minio
    ports:
      - "9000:9000"
      - "9001:9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    command: server /data --console-address ":9001"
    volumes:
      - minio_data:/data

volumes:
  postgres_data:
  minio_data:
```

- [ ] **Step 2: Crear `backend/Dockerfile`**

```dockerfile
FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
```

- [ ] **Step 3: Crear `backend/requirements.txt`**

```
fastapi==0.115.5
uvicorn[standard]==0.32.1
sqlalchemy[asyncio]==2.0.36
asyncpg==0.30.0
alembic==1.14.0
pydantic-settings==2.6.1
pydantic[email]==2.10.3
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.12
celery[redis]==5.4.0
redis==5.2.1
slowapi==0.1.9
resend==2.4.0
httpx==0.28.1

# Testing
pytest==8.3.4
pytest-asyncio==0.24.0
pytest-cov==6.0.0
```

- [ ] **Step 4: Crear `backend/.env.example`**

```
# Base de datos
DATABASE_URL=postgresql+asyncpg://reservas:reservas@db:5432/reservas
DATABASE_URL_SYNC=postgresql+psycopg2://reservas:reservas@db:5432/reservas

# Redis y Celery
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/1
CELERY_RESULT_BACKEND=redis://redis:6379/2

# JWT
SECRET_KEY=cambia-esto-por-una-clave-aleatoria-de-64-caracteres
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=30

# Email (Resend)
RESEND_API_KEY=re_xxxxxxxxxx
FROM_EMAIL=noreply@tureservas.com

# App
ENVIRONMENT=development
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
```

- [ ] **Step 5: Crear `.env` local copiando el ejemplo**

```bash
cp backend/.env.example backend/.env
# Editar backend/.env con valores reales de desarrollo local
```

- [ ] **Step 6: Inicializar git y primer commit**

```bash
cd C:\proyectos\reservas
git init
git add docker-compose.yml backend/Dockerfile backend/requirements.txt backend/.env.example
git commit -m "feat: initialize reservas SaaS project with Docker setup"
```

---

## Task 2: Configuración central (config.py)

**Files:**
- Create: `backend/app/__init__.py`
- Create: `backend/app/core/__init__.py`
- Create: `backend/app/core/config.py`

- [ ] **Step 1: Crear `backend/app/__init__.py` y `backend/app/core/__init__.py`** (vacíos)

```bash
mkdir -p backend/app/core backend/app/models backend/app/schemas
mkdir -p backend/app/api/v1/admin backend/app/api/v1/public
mkdir -p backend/app/modules/availability backend/app/modules/notifications
mkdir -p backend/app/workers backend/tests
touch backend/app/__init__.py backend/app/core/__init__.py
touch backend/app/models/__init__.py backend/app/schemas/__init__.py
touch backend/app/api/__init__.py backend/app/api/v1/__init__.py
touch backend/app/api/v1/admin/__init__.py backend/app/api/v1/public/__init__.py
touch backend/app/modules/__init__.py backend/app/modules/availability/__init__.py
touch backend/app/modules/notifications/__init__.py backend/app/workers/__init__.py
touch backend/tests/__init__.py
```

- [ ] **Step 2: Crear `backend/app/core/config.py`**

```python
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str
    DATABASE_URL_SYNC: str

    REDIS_URL: str
    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str

    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    RESEND_API_KEY: str = ""
    FROM_EMAIL: str = "noreply@tureservas.com"

    ENVIRONMENT: str = "development"
    ALLOWED_ORIGINS: str = "http://localhost:5173"

    @property
    def origins_list(self) -> list[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
```

- [ ] **Step 3: Commit**

```bash
git add backend/app/
git commit -m "feat: add project structure and central config"
```

---

## Task 3: Base de datos — async engine y RLS

**Files:**
- Create: `backend/app/core/database.py`
- Create: `backend/alembic.ini`
- Create: `backend/alembic/env.py`

- [ ] **Step 1: Crear `backend/app/core/database.py`**

```python
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text, event
from app.core.config import settings


engine = create_async_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    pass


async def set_rls_tenant(session: AsyncSession, tenant_id: str) -> None:
    """Inyecta el tenant_id en la sesión de PostgreSQL para que RLS filtre automáticamente."""
    await session.execute(
        text("SELECT set_config('app.current_tenant_id', :tid, true)"),
        {"tid": str(tenant_id)},
    )


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
```

- [ ] **Step 2: Instalar alembic y crear estructura**

```bash
cd backend
pip install alembic asyncpg psycopg2-binary
alembic init alembic
```

- [ ] **Step 3: Reemplazar `backend/alembic/env.py`**

```python
import asyncio
from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context

from app.core.config import settings
from app.core.database import Base

# Importar todos los modelos para que Alembic los detecte
import app.models  # noqa: F401

config = context.config
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=settings.DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

- [ ] **Step 4: Crear `backend/app/models/__init__.py` que importe todos los modelos**

```python
# Importar aquí para que Alembic detecte todos los modelos
from app.models.tenant import Tenant  # noqa
from app.models.user import User  # noqa
from app.models.service import Service  # noqa
from app.models.staff import StaffMember  # noqa
from app.models.availability import AvailabilityRule, AvailabilityException  # noqa
from app.models.booking import Booking, BookingStatusLog  # noqa
from app.models.notification import NotificationLog  # noqa
```

- [ ] **Step 5: Commit**

```bash
git add backend/app/core/database.py backend/alembic/ backend/alembic.ini
git commit -m "feat: add async database engine and alembic setup"
```

---

## Task 4: Modelos SQLAlchemy

**Files:**
- Create: `backend/app/models/base.py`
- Create: `backend/app/models/tenant.py`
- Create: `backend/app/models/user.py`
- Create: `backend/app/models/service.py`
- Create: `backend/app/models/staff.py`
- Create: `backend/app/models/availability.py`
- Create: `backend/app/models/booking.py`
- Create: `backend/app/models/notification.py`

- [ ] **Step 1: Crear `backend/app/models/base.py`**

```python
import uuid
from datetime import datetime, timezone
from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class UUIDMixin:
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
```

- [ ] **Step 2: Crear `backend/app/models/tenant.py`**

```python
import uuid
from sqlalchemy import String, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class Tenant(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "tenants"

    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), nullable=False, default="America/Bogota")
    plan: Mapped[str] = mapped_column(String(20), nullable=False, default="free")
    max_bookings_per_month: Mapped[int] = mapped_column(nullable=False, default=30)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    logo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    deleted_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    users: Mapped[list["User"]] = relationship("User", back_populates="tenant")
    services: Mapped[list["Service"]] = relationship("Service", back_populates="tenant")
    staff: Mapped[list["StaffMember"]] = relationship("StaffMember", back_populates="tenant")
    bookings: Mapped[list["Booking"]] = relationship("Booking", back_populates="tenant")
```

- [ ] **Step 3: Crear `backend/app/models/user.py`**

```python
from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class User(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "users"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True
    )
    email: Mapped[str] = mapped_column(String(254), nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="admin")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    refresh_token_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)

    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="users")
```

- [ ] **Step 4: Crear `backend/app/models/service.py`**

```python
from decimal import Decimal
from sqlalchemy import String, Boolean, Numeric, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class Service(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "services"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    duration_min: Mapped[int] = mapped_column(nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    deleted_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="services")
    bookings: Mapped[list["Booking"]] = relationship("Booking", back_populates="service")
```

- [ ] **Step 5: Crear `backend/app/models/staff.py`**

```python
from sqlalchemy import String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class StaffMember(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "staff_members"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str | None] = mapped_column(String(254), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    deleted_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="staff")
    availability_rules: Mapped[list["AvailabilityRule"]] = relationship(
        "AvailabilityRule", back_populates="staff_member"
    )
    bookings: Mapped[list["Booking"]] = relationship("Booking", back_populates="staff_member")
```

- [ ] **Step 6: Crear `backend/app/models/availability.py`**

```python
from datetime import time, date, datetime
from sqlalchemy import String, Boolean, ForeignKey, Time, Date, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class AvailabilityRule(UUIDMixin, TimestampMixin, Base):
    """Horario recurrente: ej. Lunes 09:00-18:00"""
    __tablename__ = "availability_rules"

    staff_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("staff_members.id"), nullable=False, index=True
    )
    # 0=Lunes, 1=Martes, ..., 6=Domingo
    day_of_week: Mapped[int] = mapped_column(nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)

    staff_member: Mapped["StaffMember"] = relationship(
        "StaffMember", back_populates="availability_rules"
    )


class AvailabilityException(UUIDMixin, TimestampMixin, Base):
    """Excepciones: vacaciones, festivos, cierre anticipado"""
    __tablename__ = "availability_exceptions"

    staff_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("staff_members.id"), nullable=False, index=True
    )
    exception_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    is_full_day: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    start_time: Mapped[time | None] = mapped_column(Time, nullable=True)
    end_time: Mapped[time | None] = mapped_column(Time, nullable=True)
    reason: Mapped[str | None] = mapped_column(String(200), nullable=True)
```

- [ ] **Step 7: Crear `backend/app/models/booking.py`**

```python
from datetime import datetime
from sqlalchemy import String, ForeignKey, DateTime, Text, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class Booking(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "bookings"
    __table_args__ = (
        Index("ix_bookings_tenant_starts", "tenant_id", "starts_at"),
        Index("ix_bookings_staff_starts", "staff_id", "starts_at"),
    )

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True
    )
    service_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("services.id"), nullable=False
    )
    staff_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("staff_members.id"), nullable=False
    )

    # Datos del cliente final (sin cuenta)
    client_name: Mapped[str] = mapped_column(String(200), nullable=False)
    client_email: Mapped[str] = mapped_column(String(254), nullable=False)
    client_phone: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # Tiempos siempre en UTC
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # pending | confirmed | cancelled | no_show | completed
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="confirmed")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="bookings")
    service: Mapped["Service"] = relationship("Service", back_populates="bookings")
    staff_member: Mapped["StaffMember"] = relationship("StaffMember", back_populates="bookings")
    status_logs: Mapped[list["BookingStatusLog"]] = relationship(
        "BookingStatusLog", back_populates="booking"
    )
    notifications: Mapped[list["NotificationLog"]] = relationship(
        "NotificationLog", back_populates="booking"
    )


class BookingStatusLog(UUIDMixin, Base):
    __tablename__ = "booking_status_logs"

    booking_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("bookings.id"), nullable=False, index=True
    )
    old_status: Mapped[str] = mapped_column(String(20), nullable=False)
    new_status: Mapped[str] = mapped_column(String(20), nullable=False)
    changed_by: Mapped[str | None] = mapped_column(String(254), nullable=True)
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    booking: Mapped["Booking"] = relationship("Booking", back_populates="status_logs")
```

- [ ] **Step 8: Crear `backend/app/models/notification.py`**

```python
from datetime import datetime
from sqlalchemy import String, ForeignKey, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base
from app.models.base import UUIDMixin


class NotificationLog(UUIDMixin, Base):
    __tablename__ = "notification_logs"

    booking_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("bookings.id"), nullable=False, index=True
    )
    notification_type: Mapped[str] = mapped_column(String(50), nullable=False)  # confirmation | reminder | cancellation
    channel: Mapped[str] = mapped_column(String(20), nullable=False, default="email")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")  # pending | sent | failed
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    booking: Mapped["Booking"] = relationship("Booking", back_populates="notifications")
```

- [ ] **Step 9: Generar primera migración**

```bash
cd backend
alembic revision --autogenerate -m "create_all_tables"
alembic upgrade head
```

Esperado: tablas creadas en PostgreSQL sin errores.

- [ ] **Step 10: Commit**

```bash
git add backend/app/models/ backend/alembic/versions/
git commit -m "feat: add all SQLAlchemy models and initial migration"
```

---

## Task 5: Seguridad — JWT y bcrypt

**Files:**
- Create: `backend/app/core/security.py`

- [ ] **Step 1: Escribir test**

```python
# backend/tests/test_security.py
import pytest
from app.core.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token,
    decode_access_token,
)


def test_password_hashing():
    password = "MiPassword123!"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong", hashed)


def test_access_token_roundtrip():
    data = {"sub": "user-uuid-123", "tenant_id": "tenant-uuid-456"}
    token = create_access_token(data)
    decoded = decode_access_token(token)
    assert decoded["sub"] == "user-uuid-123"
    assert decoded["tenant_id"] == "tenant-uuid-456"


def test_refresh_token_is_different_from_access():
    data = {"sub": "user-uuid-123"}
    access = create_access_token(data)
    refresh = create_refresh_token(data)
    assert access != refresh
```

- [ ] **Step 2: Correr test y verificar que falla**

```bash
cd backend
pytest tests/test_security.py -v
```
Esperado: FAIL — módulo no existe.

- [ ] **Step 3: Crear `backend/app/core/security.py`**

```python
from datetime import datetime, timedelta, timezone
from typing import Any
from jose import jwt, JWTError
from passlib.context import CryptContext
from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(data: dict[str, Any]) -> str:
    payload = data.copy()
    payload["exp"] = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload["type"] = "access"
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: dict[str, Any]) -> str:
    payload = data.copy()
    payload["exp"] = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    payload["type"] = "refresh"
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            raise ValueError("Not an access token")
        return payload
    except JWTError as e:
        raise ValueError(f"Invalid token: {e}")
```

- [ ] **Step 4: Correr test y verificar que pasa**

```bash
pytest tests/test_security.py -v
```
Esperado: 3 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add backend/app/core/security.py backend/tests/test_security.py
git commit -m "feat: add JWT and bcrypt security utilities with tests"
```

---

## Task 6: Dependencies de FastAPI

**Files:**
- Create: `backend/app/core/dependencies.py`

- [ ] **Step 1: Crear `backend/app/core/dependencies.py`**

```python
import uuid
from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db, set_rls_tenant
from app.core.security import decode_access_token
from app.models.user import User
from app.models.tenant import Tenant

bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    token = credentials.credentials
    try:
        payload = decode_access_token(token)
        user_id = uuid.UUID(payload["sub"])
        tenant_id = uuid.UUID(payload["tenant_id"])
    except (ValueError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
        )

    # Activar RLS para esta sesión
    await set_rls_tenant(db, str(tenant_id))

    result = await db.execute(select(User).where(User.id == user_id, User.is_active == True))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario no encontrado")

    return user


async def get_tenant_by_slug(slug: str, db: AsyncSession) -> Tenant:
    result = await db.execute(
        select(Tenant).where(Tenant.slug == slug, Tenant.is_active == True, Tenant.deleted_at == None)
    )
    tenant = result.scalar_one_or_none()
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Negocio no encontrado")
    return tenant


# Tipos anotados para inyección
CurrentUser = Annotated[User, Depends(get_current_user)]
DB = Annotated[AsyncSession, Depends(get_db)]
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/core/dependencies.py
git commit -m "feat: add FastAPI dependencies for auth and tenant resolution"
```

---

## Task 7: Schemas Pydantic

**Files:**
- Create: `backend/app/schemas/auth.py`
- Create: `backend/app/schemas/tenant.py`
- Create: `backend/app/schemas/service.py`
- Create: `backend/app/schemas/staff.py`
- Create: `backend/app/schemas/availability.py`
- Create: `backend/app/schemas/booking.py`

- [ ] **Step 1: Crear `backend/app/schemas/auth.py`**

```python
from pydantic import BaseModel, EmailStr


class RegisterRequest(BaseModel):
    business_name: str
    slug: str
    timezone: str = "America/Bogota"
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str
```

- [ ] **Step 2: Crear `backend/app/schemas/tenant.py`**

```python
import uuid
from pydantic import BaseModel


class TenantPublic(BaseModel):
    id: uuid.UUID
    slug: str
    name: str
    timezone: str
    plan: str

    model_config = {"from_attributes": True}
```

- [ ] **Step 3: Crear `backend/app/schemas/service.py`**

```python
import uuid
from decimal import Decimal
from pydantic import BaseModel


class ServiceCreate(BaseModel):
    name: str
    duration_min: int
    price: Decimal = Decimal("0")


class ServiceUpdate(BaseModel):
    name: str | None = None
    duration_min: int | None = None
    price: Decimal | None = None
    is_active: bool | None = None


class ServiceOut(BaseModel):
    id: uuid.UUID
    name: str
    duration_min: int
    price: Decimal
    is_active: bool

    model_config = {"from_attributes": True}
```

- [ ] **Step 4: Crear `backend/app/schemas/staff.py`**

```python
import uuid
from pydantic import BaseModel, EmailStr


class StaffCreate(BaseModel):
    name: str
    email: EmailStr | None = None


class StaffUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    is_active: bool | None = None


class StaffOut(BaseModel):
    id: uuid.UUID
    name: str
    email: str | None
    is_active: bool

    model_config = {"from_attributes": True}
```

- [ ] **Step 5: Crear `backend/app/schemas/availability.py`**

```python
import uuid
from datetime import time, date
from pydantic import BaseModel


class AvailabilityRuleCreate(BaseModel):
    staff_id: uuid.UUID
    day_of_week: int  # 0=Lunes ... 6=Domingo
    start_time: time
    end_time: time


class AvailabilityRuleOut(BaseModel):
    id: uuid.UUID
    staff_id: uuid.UUID
    day_of_week: int
    start_time: time
    end_time: time

    model_config = {"from_attributes": True}


class AvailabilityExceptionCreate(BaseModel):
    staff_id: uuid.UUID
    exception_date: date
    is_full_day: bool = True
    start_time: time | None = None
    end_time: time | None = None
    reason: str | None = None


class SlotOut(BaseModel):
    staff_id: uuid.UUID
    staff_name: str
    starts_at: str  # ISO 8601 en hora local del negocio
    ends_at: str
```

- [ ] **Step 6: Crear `backend/app/schemas/booking.py`**

```python
import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr


class BookingCreate(BaseModel):
    service_id: uuid.UUID
    staff_id: uuid.UUID
    starts_at: datetime  # cliente envía en hora local del negocio (naive)
    client_name: str
    client_email: EmailStr
    client_phone: str | None = None
    notes: str | None = None


class BookingOut(BaseModel):
    id: uuid.UUID
    service_id: uuid.UUID
    staff_id: uuid.UUID
    client_name: str
    client_email: str
    client_phone: str | None
    starts_at: datetime
    ends_at: datetime
    status: str
    notes: str | None

    model_config = {"from_attributes": True}


class BookingStatusUpdate(BaseModel):
    status: str  # confirmed | cancelled | no_show | completed
    notes: str | None = None
```

- [ ] **Step 7: Commit**

```bash
git add backend/app/schemas/
git commit -m "feat: add all Pydantic schemas"
```

---

## Task 8: Conftest de tests

**Files:**
- Create: `backend/tests/conftest.py`
- Create: `backend/pytest.ini`

- [ ] **Step 1: Crear `backend/pytest.ini`**

```ini
[pytest]
asyncio_mode = auto
testpaths = tests
```

- [ ] **Step 2: Crear `backend/tests/conftest.py`**

```python
import asyncio
import uuid
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.pool import NullPool

from app.main import app
from app.core.database import Base, get_db
from app.core.security import hash_password
from app.models.tenant import Tenant
from app.models.user import User

TEST_DATABASE_URL = "postgresql+asyncpg://reservas:reservas@localhost:5432/reservas_test"

test_engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
TestSessionLocal = async_sessionmaker(bind=test_engine, class_=AsyncSession, expire_on_commit=False)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def create_tables():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db():
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db):
    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def tenant(db):
    t = Tenant(
        slug=f"test-biz-{uuid.uuid4().hex[:8]}",
        name="Test Business",
        timezone="America/Bogota",
    )
    db.add(t)
    await db.commit()
    await db.refresh(t)
    return t


@pytest_asyncio.fixture
async def user(db, tenant):
    u = User(
        tenant_id=tenant.id,
        email=f"admin-{uuid.uuid4().hex[:6]}@test.com",
        password_hash=hash_password("TestPass123!"),
    )
    db.add(u)
    await db.commit()
    await db.refresh(u)
    return u


@pytest_asyncio.fixture
async def auth_headers(client, tenant, user):
    response = await client.post("/api/v1/auth/login", json={
        "email": user.email,
        "password": "TestPass123!",
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
```

- [ ] **Step 3: Crear base de datos de test**

```bash
# En PostgreSQL, crear la base de datos de test
psql -U reservas -h localhost -c "CREATE DATABASE reservas_test;"
```

- [ ] **Step 4: Commit**

```bash
git add backend/tests/conftest.py backend/pytest.ini
git commit -m "test: add pytest fixtures with async client and test database"
```

---

## Task 9: Autenticación — Register y Login

**Files:**
- Create: `backend/app/api/v1/auth.py`

- [ ] **Step 1: Escribir tests**

```python
# backend/tests/test_auth.py
import pytest


async def test_register_creates_tenant_and_user(client):
    response = await client.post("/api/v1/auth/register", json={
        "business_name": "Mi Barbería",
        "slug": "mi-barberia",
        "timezone": "America/Bogota",
        "email": "owner@barberia.com",
        "password": "SecurePass123!",
    })
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


async def test_register_duplicate_slug_fails(client):
    payload = {
        "business_name": "Otro Negocio",
        "slug": "slug-unico",
        "email": "a@a.com",
        "password": "SecurePass123!",
    }
    await client.post("/api/v1/auth/register", json=payload)
    payload["email"] = "b@b.com"
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 409


async def test_login_returns_tokens(client, user):
    response = await client.post("/api/v1/auth/login", json={
        "email": user.email,
        "password": "TestPass123!",
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


async def test_login_wrong_password_fails(client, user):
    response = await client.post("/api/v1/auth/login", json={
        "email": user.email,
        "password": "wrongpassword",
    })
    assert response.status_code == 401
```

- [ ] **Step 2: Correr tests para verificar que fallan**

```bash
pytest tests/test_auth.py -v
```
Esperado: FAIL — rutas no existen.

- [ ] **Step 3: Crear `backend/app/api/v1/auth.py`**

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token
from app.models.tenant import Tenant
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)):
    # Verificar slug único
    existing = await db.execute(select(Tenant).where(Tenant.slug == payload.slug))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="El slug ya está en uso")

    # Verificar email único
    existing_user = await db.execute(select(User).where(User.email == payload.email))
    if existing_user.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Email ya registrado")

    tenant = Tenant(
        slug=payload.slug,
        name=payload.business_name,
        timezone=payload.timezone,
    )
    db.add(tenant)
    await db.flush()

    user = User(
        tenant_id=tenant.id,
        email=payload.email,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    await db.commit()

    token_data = {"sub": str(user.id), "tenant_id": str(tenant.id)}
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
    )


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == payload.email, User.is_active == True))
    user = result.scalar_one_or_none()

    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    token_data = {"sub": str(user.id), "tenant_id": str(user.tenant_id)}
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
    )
```

- [ ] **Step 4: Correr tests y verificar que pasan**

```bash
pytest tests/test_auth.py -v
```
Esperado: 4 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add backend/app/api/v1/auth.py backend/tests/test_auth.py
git commit -m "feat: add register and login endpoints with tests"
```

---

## Task 10: Admin — Services CRUD

**Files:**
- Create: `backend/app/api/v1/admin/services.py`
- Create: `backend/tests/test_services.py`

- [ ] **Step 1: Escribir tests**

```python
# backend/tests/test_services.py
import pytest


async def test_create_service(client, auth_headers):
    response = await client.post("/api/v1/admin/services", json={
        "name": "Corte de cabello",
        "duration_min": 30,
        "price": "15000",
    }, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Corte de cabello"
    assert data["duration_min"] == 30


async def test_list_services_only_own_tenant(client, auth_headers):
    await client.post("/api/v1/admin/services", json={
        "name": "Servicio A", "duration_min": 20, "price": "10000"
    }, headers=auth_headers)

    response = await client.get("/api/v1/admin/services", headers=auth_headers)
    assert response.status_code == 200
    services = response.json()
    assert len(services) >= 1
    assert all(s["name"] for s in services)


async def test_update_service(client, auth_headers):
    create = await client.post("/api/v1/admin/services", json={
        "name": "Barba", "duration_min": 20, "price": "8000"
    }, headers=auth_headers)
    service_id = create.json()["id"]

    response = await client.patch(f"/api/v1/admin/services/{service_id}", json={
        "price": "9000"
    }, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["price"] == "9000"


async def test_delete_service(client, auth_headers):
    create = await client.post("/api/v1/admin/services", json={
        "name": "Fade", "duration_min": 45, "price": "20000"
    }, headers=auth_headers)
    service_id = create.json()["id"]

    response = await client.delete(f"/api/v1/admin/services/{service_id}", headers=auth_headers)
    assert response.status_code == 204
```

- [ ] **Step 2: Correr tests para verificar que fallan**

```bash
pytest tests/test_services.py -v
```

- [ ] **Step 3: Crear `backend/app/api/v1/admin/services.py`**

```python
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from app.core.dependencies import CurrentUser, DB
from app.core.database import set_rls_tenant
from app.models.service import Service
from app.schemas.service import ServiceCreate, ServiceUpdate, ServiceOut

router = APIRouter(prefix="/admin/services", tags=["admin-services"])


@router.get("", response_model=list[ServiceOut])
async def list_services(current_user: CurrentUser, db: DB):
    await set_rls_tenant(db, str(current_user.tenant_id))
    result = await db.execute(
        select(Service).where(
            Service.tenant_id == current_user.tenant_id,
            Service.deleted_at == None
        )
    )
    return result.scalars().all()


@router.post("", response_model=ServiceOut, status_code=201)
async def create_service(payload: ServiceCreate, current_user: CurrentUser, db: DB):
    service = Service(tenant_id=current_user.tenant_id, **payload.model_dump())
    db.add(service)
    await db.commit()
    await db.refresh(service)
    return service


@router.patch("/{service_id}", response_model=ServiceOut)
async def update_service(service_id: uuid.UUID, payload: ServiceUpdate, current_user: CurrentUser, db: DB):
    result = await db.execute(
        select(Service).where(Service.id == service_id, Service.tenant_id == current_user.tenant_id)
    )
    service = result.scalar_one_or_none()
    if not service:
        raise HTTPException(status_code=404, detail="Servicio no encontrado")

    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(service, field, value)
    await db.commit()
    await db.refresh(service)
    return service


@router.delete("/{service_id}", status_code=204)
async def delete_service(service_id: uuid.UUID, current_user: CurrentUser, db: DB):
    result = await db.execute(
        select(Service).where(Service.id == service_id, Service.tenant_id == current_user.tenant_id)
    )
    service = result.scalar_one_or_none()
    if not service:
        raise HTTPException(status_code=404, detail="Servicio no encontrado")
    service.deleted_at = datetime.now(timezone.utc)
    await db.commit()
```

- [ ] **Step 4: Correr tests y verificar que pasan**

```bash
pytest tests/test_services.py -v
```

- [ ] **Step 5: Commit**

```bash
git add backend/app/api/v1/admin/services.py backend/tests/test_services.py
git commit -m "feat: add services CRUD with soft delete and tests"
```

---

## Task 11: Admin — Staff CRUD

**Files:**
- Create: `backend/app/api/v1/admin/staff.py`
- Create: `backend/tests/test_staff.py`

- [ ] **Step 1: Escribir tests**

```python
# backend/tests/test_staff.py
async def test_create_staff(client, auth_headers):
    response = await client.post("/api/v1/admin/staff", json={
        "name": "Pedro González",
        "email": "pedro@barberia.com",
    }, headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["name"] == "Pedro González"


async def test_list_staff(client, auth_headers):
    await client.post("/api/v1/admin/staff", json={"name": "Luis"}, headers=auth_headers)
    response = await client.get("/api/v1/admin/staff", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) >= 1


async def test_update_staff(client, auth_headers):
    create = await client.post("/api/v1/admin/staff", json={"name": "Carlos"}, headers=auth_headers)
    staff_id = create.json()["id"]
    response = await client.patch(f"/api/v1/admin/staff/{staff_id}", json={"name": "Carlos M."}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Carlos M."
```

- [ ] **Step 2: Correr tests para verificar que fallan**

```bash
pytest tests/test_staff.py -v
```

- [ ] **Step 3: Crear `backend/app/api/v1/admin/staff.py`**

```python
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from app.core.dependencies import CurrentUser, DB
from app.core.database import set_rls_tenant
from app.models.staff import StaffMember
from app.schemas.staff import StaffCreate, StaffUpdate, StaffOut

router = APIRouter(prefix="/admin/staff", tags=["admin-staff"])


@router.get("", response_model=list[StaffOut])
async def list_staff(current_user: CurrentUser, db: DB):
    await set_rls_tenant(db, str(current_user.tenant_id))
    result = await db.execute(
        select(StaffMember).where(
            StaffMember.tenant_id == current_user.tenant_id,
            StaffMember.deleted_at == None
        )
    )
    return result.scalars().all()


@router.post("", response_model=StaffOut, status_code=201)
async def create_staff(payload: StaffCreate, current_user: CurrentUser, db: DB):
    member = StaffMember(tenant_id=current_user.tenant_id, **payload.model_dump())
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member


@router.patch("/{staff_id}", response_model=StaffOut)
async def update_staff(staff_id: uuid.UUID, payload: StaffUpdate, current_user: CurrentUser, db: DB):
    result = await db.execute(
        select(StaffMember).where(StaffMember.id == staff_id, StaffMember.tenant_id == current_user.tenant_id)
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(member, field, value)
    await db.commit()
    await db.refresh(member)
    return member


@router.delete("/{staff_id}", status_code=204)
async def delete_staff(staff_id: uuid.UUID, current_user: CurrentUser, db: DB):
    result = await db.execute(
        select(StaffMember).where(StaffMember.id == staff_id, StaffMember.tenant_id == current_user.tenant_id)
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    member.deleted_at = datetime.now(timezone.utc)
    await db.commit()
```

- [ ] **Step 4: Correr tests y verificar que pasan**

```bash
pytest tests/test_staff.py -v
```

- [ ] **Step 5: Commit**

```bash
git add backend/app/api/v1/admin/staff.py backend/tests/test_staff.py
git commit -m "feat: add staff CRUD with tests"
```

---

## Task 12: Admin — Availability Rules

**Files:**
- Create: `backend/app/api/v1/admin/availability.py`

- [ ] **Step 1: Escribir tests en `backend/tests/test_availability.py`**

```python
# backend/tests/test_availability.py
import pytest
import uuid


async def test_create_availability_rule(client, auth_headers, db, tenant):
    from app.models.staff import StaffMember
    staff = StaffMember(tenant_id=tenant.id, name="Pedro")
    db.add(staff)
    await db.commit()
    await db.refresh(staff)

    response = await client.post("/api/v1/admin/availability/rules", json={
        "staff_id": str(staff.id),
        "day_of_week": 0,
        "start_time": "09:00:00",
        "end_time": "18:00:00",
    }, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["day_of_week"] == 0
    assert data["start_time"] == "09:00:00"


async def test_list_availability_rules(client, auth_headers, db, tenant):
    from app.models.staff import StaffMember
    staff = StaffMember(tenant_id=tenant.id, name="Luis")
    db.add(staff)
    await db.commit()
    await db.refresh(staff)

    await client.post("/api/v1/admin/availability/rules", json={
        "staff_id": str(staff.id),
        "day_of_week": 1,
        "start_time": "08:00:00",
        "end_time": "17:00:00",
    }, headers=auth_headers)

    response = await client.get(f"/api/v1/admin/availability/rules?staff_id={staff.id}", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 1
```

- [ ] **Step 2: Crear `backend/app/api/v1/admin/availability.py`**

```python
import uuid
from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from app.core.dependencies import CurrentUser, DB
from app.core.database import set_rls_tenant
from app.models.availability import AvailabilityRule, AvailabilityException
from app.models.staff import StaffMember
from app.schemas.availability import (
    AvailabilityRuleCreate, AvailabilityRuleOut,
    AvailabilityExceptionCreate,
)

router = APIRouter(prefix="/admin/availability", tags=["admin-availability"])


async def _get_staff_or_404(staff_id: uuid.UUID, tenant_id: uuid.UUID, db) -> StaffMember:
    result = await db.execute(
        select(StaffMember).where(StaffMember.id == staff_id, StaffMember.tenant_id == tenant_id)
    )
    staff = result.scalar_one_or_none()
    if not staff:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    return staff


@router.get("/rules", response_model=list[AvailabilityRuleOut])
async def list_rules(staff_id: uuid.UUID, current_user: CurrentUser, db: DB):
    await set_rls_tenant(db, str(current_user.tenant_id))
    await _get_staff_or_404(staff_id, current_user.tenant_id, db)
    result = await db.execute(select(AvailabilityRule).where(AvailabilityRule.staff_id == staff_id))
    return result.scalars().all()


@router.post("/rules", response_model=AvailabilityRuleOut, status_code=201)
async def create_rule(payload: AvailabilityRuleCreate, current_user: CurrentUser, db: DB):
    await set_rls_tenant(db, str(current_user.tenant_id))
    await _get_staff_or_404(payload.staff_id, current_user.tenant_id, db)
    rule = AvailabilityRule(**payload.model_dump())
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule


@router.delete("/rules/{rule_id}", status_code=204)
async def delete_rule(rule_id: uuid.UUID, current_user: CurrentUser, db: DB):
    await set_rls_tenant(db, str(current_user.tenant_id))
    result = await db.execute(select(AvailabilityRule).where(AvailabilityRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Regla no encontrada")
    await db.delete(rule)
    await db.commit()


@router.post("/exceptions", status_code=201)
async def create_exception(payload: AvailabilityExceptionCreate, current_user: CurrentUser, db: DB):
    await set_rls_tenant(db, str(current_user.tenant_id))
    await _get_staff_or_404(payload.staff_id, current_user.tenant_id, db)
    exc = AvailabilityException(**payload.model_dump())
    db.add(exc)
    await db.commit()
    return {"detail": "Excepción creada"}
```

- [ ] **Step 3: Correr tests y verificar que pasan**

```bash
pytest tests/test_availability.py -v
```

- [ ] **Step 4: Commit**

```bash
git add backend/app/api/v1/admin/availability.py backend/tests/test_availability.py
git commit -m "feat: add availability rules and exceptions endpoints with tests"
```

---

## Task 13: Motor de disponibilidad (AvailabilityEngine)

**Files:**
- Create: `backend/app/modules/availability/engine.py`

- [ ] **Step 1: Escribir tests del motor en `backend/tests/test_availability_engine.py`**

```python
# backend/tests/test_availability_engine.py
import pytest
from datetime import date, time, datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from app.modules.availability.engine import AvailabilityEngine


def make_rule(day_of_week: int, start: str, end: str):
    class FakeRule:
        pass
    r = FakeRule()
    r.day_of_week = day_of_week
    r.start_time = time.fromisoformat(start)
    r.end_time = time.fromisoformat(end)
    return r


def make_booking(starts_at: datetime, ends_at: datetime):
    class FakeBooking:
        pass
    b = FakeBooking()
    b.starts_at = starts_at
    b.ends_at = ends_at
    return b


def test_generates_slots_from_rule():
    # Lunes, de 9 a 11, servicio de 60 min → 2 slots
    tz = ZoneInfo("America/Bogota")
    target_date = date(2026, 6, 1)  # Lunes
    rules = [make_rule(0, "09:00", "11:00")]
    engine = AvailabilityEngine(timezone_str="America/Bogota", duration_min=60)
    slots = engine.compute_slots(target_date, rules, existing_bookings=[], exceptions=[])
    assert len(slots) == 2
    assert slots[0].astimezone(tz).hour == 9
    assert slots[1].astimezone(tz).hour == 10


def test_existing_booking_removes_slot():
    tz = ZoneInfo("America/Bogota")
    target_date = date(2026, 6, 1)  # Lunes
    rules = [make_rule(0, "09:00", "11:00")]

    booked_start = datetime(2026, 6, 1, 14, 0, tzinfo=timezone.utc)  # 9am Bogotá
    booked_end = datetime(2026, 6, 1, 15, 0, tzinfo=timezone.utc)    # 10am Bogotá
    bookings = [make_booking(booked_start, booked_end)]

    engine = AvailabilityEngine(timezone_str="America/Bogota", duration_min=60)
    slots = engine.compute_slots(target_date, rules, existing_bookings=bookings, exceptions=[])
    assert len(slots) == 1


def test_full_day_exception_returns_no_slots():
    target_date = date(2026, 6, 1)
    rules = [make_rule(0, "09:00", "18:00")]

    class FakeException:
        exception_date = target_date
        is_full_day = True
        start_time = None
        end_time = None

    engine = AvailabilityEngine(timezone_str="America/Bogota", duration_min=30)
    slots = engine.compute_slots(target_date, rules, existing_bookings=[], exceptions=[FakeException()])
    assert slots == []


def test_no_rule_for_day_returns_no_slots():
    target_date = date(2026, 6, 2)  # Martes
    rules = [make_rule(0, "09:00", "18:00")]  # solo Lunes
    engine = AvailabilityEngine(timezone_str="America/Bogota", duration_min=30)
    slots = engine.compute_slots(target_date, rules, existing_bookings=[], exceptions=[])
    assert slots == []
```

- [ ] **Step 2: Correr tests para verificar que fallan**

```bash
pytest tests/test_availability_engine.py -v
```

- [ ] **Step 3: Crear `backend/app/modules/availability/engine.py`**

```python
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo


class AvailabilityEngine:
    """Calcula slots disponibles dado un conjunto de reglas y reservas existentes."""

    def __init__(self, timezone_str: str, duration_min: int):
        self.tz = ZoneInfo(timezone_str)
        self.duration = timedelta(minutes=duration_min)

    def compute_slots(
        self,
        target_date: date,
        rules: list,
        existing_bookings: list,
        exceptions: list,
    ) -> list[datetime]:
        # 1. Verificar excepciones de día completo
        for exc in exceptions:
            if exc.exception_date == target_date and exc.is_full_day:
                return []

        # 2. Encontrar regla para el día de la semana (0=Lunes)
        day_of_week = target_date.weekday()
        applicable_rules = [r for r in rules if r.day_of_week == day_of_week]
        if not applicable_rules:
            return []

        # 3. Generar todos los slots posibles según las reglas
        all_slots = []
        for rule in applicable_rules:
            # Convertir start/end a datetime UTC
            start_local = datetime(
                target_date.year, target_date.month, target_date.day,
                rule.start_time.hour, rule.start_time.minute,
                tzinfo=self.tz
            )
            end_local = datetime(
                target_date.year, target_date.month, target_date.day,
                rule.end_time.hour, rule.end_time.minute,
                tzinfo=self.tz
            )
            current = start_local
            while current + self.duration <= end_local:
                all_slots.append(current.astimezone(timezone.utc))
                current += self.duration

        # 4. Eliminar slots que se superponen con reservas existentes
        available = []
        for slot_start in all_slots:
            slot_end = slot_start + self.duration
            conflict = any(
                not (slot_end <= b.starts_at or slot_start >= b.ends_at)
                for b in existing_bookings
            )
            if not conflict:
                available.append(slot_start)

        return available
```

- [ ] **Step 4: Correr tests y verificar que pasan**

```bash
pytest tests/test_availability_engine.py -v
```
Esperado: 4 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add backend/app/modules/availability/engine.py backend/tests/test_availability_engine.py
git commit -m "feat: add availability engine with slot computation and tests"
```

---

## Task 14: Public — Slots y Booking con advisory lock

**Files:**
- Create: `backend/app/api/v1/public/slots.py`
- Create: `backend/app/api/v1/public/booking.py`
- Create: `backend/tests/test_bookings.py`

- [ ] **Step 1: Crear `backend/app/api/v1/public/slots.py`**

```python
from datetime import date
from fastapi import APIRouter, Query
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from app.core.database import get_db, set_rls_tenant
from app.core.dependencies import get_tenant_by_slug
from app.models.service import Service
from app.models.staff import StaffMember
from app.models.availability import AvailabilityRule, AvailabilityException
from app.models.booking import Booking
from app.modules.availability.engine import AvailabilityEngine
from app.schemas.availability import SlotOut

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/{slug}/slots", response_model=list[SlotOut])
async def get_available_slots(
    slug: str,
    service_id: uuid.UUID,
    target_date: date = Query(...),
    staff_id: uuid.UUID | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    tenant = await get_tenant_by_slug(slug, db)
    await set_rls_tenant(db, str(tenant.id))

    service_result = await db.execute(
        select(Service).where(Service.id == service_id, Service.tenant_id == tenant.id, Service.is_active == True)
    )
    service = service_result.scalar_one_or_none()
    if not service:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Servicio no encontrado")

    staff_filter = [StaffMember.tenant_id == tenant.id, StaffMember.is_active == True, StaffMember.deleted_at == None]
    if staff_id:
        staff_filter.append(StaffMember.id == staff_id)

    staff_result = await db.execute(select(StaffMember).where(*staff_filter))
    staff_list = staff_result.scalars().all()

    all_slots: list[SlotOut] = []
    engine = AvailabilityEngine(timezone_str=tenant.timezone, duration_min=service.duration_min)

    for staff_member in staff_list:
        rules_result = await db.execute(
            select(AvailabilityRule).where(AvailabilityRule.staff_id == staff_member.id)
        )
        rules = rules_result.scalars().all()

        exc_result = await db.execute(
            select(AvailabilityException).where(
                AvailabilityException.staff_id == staff_member.id,
                AvailabilityException.exception_date == target_date,
            )
        )
        exceptions = exc_result.scalars().all()

        bookings_result = await db.execute(
            select(Booking).where(
                Booking.staff_id == staff_member.id,
                Booking.deleted_at == None,
                Booking.status.notin_(["cancelled"]),
            )
        )
        existing_bookings = [
            b for b in bookings_result.scalars().all()
            if b.starts_at.date() == target_date
        ]

        slots_utc = engine.compute_slots(target_date, rules, existing_bookings, exceptions)

        from zoneinfo import ZoneInfo
        tz = ZoneInfo(tenant.timezone)
        for slot_start in slots_utc:
            slot_end = slot_start + __import__("datetime").timedelta(minutes=service.duration_min)
            all_slots.append(SlotOut(
                staff_id=staff_member.id,
                staff_name=staff_member.name,
                starts_at=slot_start.astimezone(tz).isoformat(),
                ends_at=slot_end.astimezone(tz).isoformat(),
            ))

    return all_slots
```

- [ ] **Step 2: Escribir tests de booking**

```python
# backend/tests/test_bookings.py
import pytest
import uuid
from datetime import datetime, timezone, timedelta


async def _setup_tenant_data(client, auth_headers, db, tenant):
    """Helper: crea servicio y staff con horario para tests."""
    from app.models.staff import StaffMember
    from app.models.service import Service
    from app.models.availability import AvailabilityRule
    from datetime import time

    staff = StaffMember(tenant_id=tenant.id, name="Barbero Test")
    service = Service(tenant_id=tenant.id, name="Corte", duration_min=30, price=15000)
    db.add(staff)
    db.add(service)
    await db.commit()
    await db.refresh(staff)
    await db.refresh(service)

    rule = AvailabilityRule(
        staff_id=staff.id,
        day_of_week=0,
        start_time=time(9, 0),
        end_time=time(18, 0),
    )
    db.add(rule)
    await db.commit()
    return staff, service


async def test_create_booking_succeeds(client, auth_headers, db, tenant):
    staff, service = await _setup_tenant_data(client, auth_headers, db, tenant)

    response = await client.post(f"/api/v1/public/{tenant.slug}/bookings", json={
        "service_id": str(service.id),
        "staff_id": str(staff.id),
        "starts_at": "2026-06-01T10:00:00",
        "client_name": "Juan Pérez",
        "client_email": "juan@example.com",
        "client_phone": "3001234567",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "confirmed"
    assert data["client_name"] == "Juan Pérez"


async def test_double_booking_same_slot_fails(client, auth_headers, db, tenant):
    staff, service = await _setup_tenant_data(client, auth_headers, db, tenant)
    payload = {
        "service_id": str(service.id),
        "staff_id": str(staff.id),
        "starts_at": "2026-06-01T11:00:00",
        "client_name": "María López",
        "client_email": "maria@example.com",
    }
    r1 = await client.post(f"/api/v1/public/{tenant.slug}/bookings", json=payload)
    r2 = await client.post(f"/api/v1/public/{tenant.slug}/bookings", json={**payload, "client_name": "Ana García", "client_email": "ana@example.com"})

    assert r1.status_code == 201
    assert r2.status_code == 409


async def test_booking_nonexistent_slug_fails(client):
    response = await client.post("/api/v1/public/negocio-inexistente/bookings", json={
        "service_id": str(uuid.uuid4()),
        "staff_id": str(uuid.uuid4()),
        "starts_at": "2026-06-01T10:00:00",
        "client_name": "Test",
        "client_email": "test@example.com",
    })
    assert response.status_code == 404
```

- [ ] **Step 3: Crear `backend/app/api/v1/public/booking.py`**

```python
from datetime import timezone
from zoneinfo import ZoneInfo
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db, set_rls_tenant
from app.core.dependencies import get_tenant_by_slug
from app.models.service import Service
from app.models.staff import StaffMember
from app.models.booking import Booking
from app.schemas.booking import BookingCreate, BookingOut

router = APIRouter(prefix="/public", tags=["public-booking"])


@router.post("/{slug}/bookings", response_model=BookingOut, status_code=201)
async def create_booking(slug: str, payload: BookingCreate, db: AsyncSession = Depends(get_db)):
    tenant = await get_tenant_by_slug(slug, db)
    await set_rls_tenant(db, str(tenant.id))

    # Verificar servicio pertenece al tenant
    svc_result = await db.execute(
        select(Service).where(Service.id == payload.service_id, Service.tenant_id == tenant.id, Service.is_active == True)
    )
    service = svc_result.scalar_one_or_none()
    if not service:
        raise HTTPException(status_code=404, detail="Servicio no encontrado")

    # Verificar staff pertenece al tenant
    staff_result = await db.execute(
        select(StaffMember).where(StaffMember.id == payload.staff_id, StaffMember.tenant_id == tenant.id, StaffMember.is_active == True)
    )
    if not staff_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Empleado no encontrado")

    # Convertir hora local del negocio → UTC
    tz = ZoneInfo(tenant.timezone)
    starts_local = payload.starts_at.replace(tzinfo=tz)
    starts_utc = starts_local.astimezone(timezone.utc)
    ends_utc = starts_utc + __import__("datetime").timedelta(minutes=service.duration_min)

    # Advisory lock + verificación de disponibilidad en una transacción atómica
    async with db.begin_nested():
        lock_key = hash(f"{payload.staff_id}{starts_utc.isoformat()}") % (2**31)
        await db.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": lock_key})

        conflict_result = await db.execute(
            select(Booking).where(
                Booking.staff_id == payload.staff_id,
                Booking.deleted_at == None,
                Booking.status.notin_(["cancelled"]),
                Booking.starts_at < ends_utc,
                Booking.ends_at > starts_utc,
            )
        )
        if conflict_result.scalar_one_or_none():
            raise HTTPException(status_code=409, detail="El horario ya está reservado")

        booking = Booking(
            tenant_id=tenant.id,
            service_id=payload.service_id,
            staff_id=payload.staff_id,
            client_name=payload.client_name,
            client_email=payload.client_email,
            client_phone=payload.client_phone,
            starts_at=starts_utc,
            ends_at=ends_utc,
            notes=payload.notes,
        )
        db.add(booking)

    await db.commit()
    await db.refresh(booking)

    # Disparar email de confirmación en background
    from app.workers.tasks import send_booking_confirmation
    send_booking_confirmation.delay(str(booking.id))

    return booking
```

- [ ] **Step 4: Correr tests y verificar que pasan**

```bash
pytest tests/test_bookings.py -v
```
Esperado: 3 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add backend/app/api/v1/public/ backend/tests/test_bookings.py
git commit -m "feat: add public booking endpoint with advisory lock anti-double-booking"
```

---

## Task 15: Admin — Gestión de reservas y Dashboard

**Files:**
- Create: `backend/app/api/v1/admin/bookings.py`
- Create: `backend/app/api/v1/admin/dashboard.py`

- [ ] **Step 1: Crear `backend/app/api/v1/admin/bookings.py`**

```python
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from app.core.dependencies import CurrentUser, DB
from app.core.database import set_rls_tenant
from app.models.booking import Booking, BookingStatusLog
from app.schemas.booking import BookingOut, BookingStatusUpdate

router = APIRouter(prefix="/admin/bookings", tags=["admin-bookings"])

VALID_STATUSES = {"confirmed", "cancelled", "no_show", "completed"}


@router.get("", response_model=list[BookingOut])
async def list_bookings(
    current_user: CurrentUser,
    db: DB,
    status: str | None = None,
):
    await set_rls_tenant(db, str(current_user.tenant_id))
    query = select(Booking).where(
        Booking.tenant_id == current_user.tenant_id,
        Booking.deleted_at == None,
    )
    if status:
        query = query.where(Booking.status == status)
    result = await db.execute(query.order_by(Booking.starts_at.desc()))
    return result.scalars().all()


@router.patch("/{booking_id}/status", response_model=BookingOut)
async def update_booking_status(
    booking_id: uuid.UUID,
    payload: BookingStatusUpdate,
    current_user: CurrentUser,
    db: DB,
):
    if payload.status not in VALID_STATUSES:
        raise HTTPException(status_code=422, detail=f"Estado inválido. Válidos: {VALID_STATUSES}")

    await set_rls_tenant(db, str(current_user.tenant_id))
    result = await db.execute(
        select(Booking).where(Booking.id == booking_id, Booking.tenant_id == current_user.tenant_id)
    )
    booking = result.scalar_one_or_none()
    if not booking:
        raise HTTPException(status_code=404, detail="Reserva no encontrada")

    log = BookingStatusLog(
        booking_id=booking.id,
        old_status=booking.status,
        new_status=payload.status,
        changed_by=current_user.email,
        changed_at=datetime.now(timezone.utc),
    )
    db.add(log)
    booking.status = payload.status
    if payload.notes:
        booking.notes = payload.notes
    await db.commit()
    await db.refresh(booking)
    return booking
```

- [ ] **Step 2: Crear `backend/app/api/v1/admin/dashboard.py`**

```python
from datetime import datetime, timezone
from calendar import monthrange
from fastapi import APIRouter
from sqlalchemy import select, func
from app.core.dependencies import CurrentUser, DB
from app.core.database import set_rls_tenant
from app.models.booking import Booking

router = APIRouter(prefix="/admin/dashboard", tags=["admin-dashboard"])


@router.get("/stats")
async def get_stats(current_user: CurrentUser, db: DB):
    await set_rls_tenant(db, str(current_user.tenant_id))

    now = datetime.now(timezone.utc)
    start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    _, last_day = monthrange(now.year, now.month)
    end_of_month = now.replace(day=last_day, hour=23, minute=59, second=59)

    total_result = await db.execute(
        select(func.count()).where(
            Booking.tenant_id == current_user.tenant_id,
            Booking.deleted_at == None,
            Booking.starts_at >= start_of_month,
            Booking.starts_at <= end_of_month,
        )
    )
    total_this_month = total_result.scalar()

    confirmed_result = await db.execute(
        select(func.count()).where(
            Booking.tenant_id == current_user.tenant_id,
            Booking.status == "confirmed",
            Booking.deleted_at == None,
            Booking.starts_at >= start_of_month,
        )
    )
    confirmed = confirmed_result.scalar()

    upcoming_result = await db.execute(
        select(func.count()).where(
            Booking.tenant_id == current_user.tenant_id,
            Booking.status.in_(["confirmed"]),
            Booking.starts_at >= now,
            Booking.deleted_at == None,
        )
    )
    upcoming = upcoming_result.scalar()

    return {
        "total_bookings_this_month": total_this_month,
        "confirmed_this_month": confirmed,
        "upcoming": upcoming,
        "month": now.strftime("%B %Y"),
    }
```

- [ ] **Step 3: Commit**

```bash
git add backend/app/api/v1/admin/bookings.py backend/app/api/v1/admin/dashboard.py
git commit -m "feat: add admin bookings management and dashboard stats"
```

---

## Task 16: Celery + Notificaciones por email

**Files:**
- Create: `backend/app/workers/celery_app.py`
- Create: `backend/app/workers/tasks.py`
- Create: `backend/app/modules/notifications/email.py`

- [ ] **Step 1: Crear `backend/app/workers/celery_app.py`**

```python
from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "reservas",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
)
```

- [ ] **Step 2: Crear `backend/app/modules/notifications/email.py`**

```python
import resend
from app.core.config import settings

resend.api_key = settings.RESEND_API_KEY


def send_booking_confirmation_email(
    to_email: str,
    client_name: str,
    business_name: str,
    service_name: str,
    starts_at_local: str,
) -> bool:
    if not settings.RESEND_API_KEY:
        print(f"[EMAIL SKIPPED - no API key] To: {to_email}")
        return True

    try:
        resend.Emails.send({
            "from": settings.FROM_EMAIL,
            "to": to_email,
            "subject": f"Confirmación de cita — {business_name}",
            "html": f"""
            <h2>¡Tu cita está confirmada! 🎉</h2>
            <p>Hola <strong>{client_name}</strong>,</p>
            <p>Tu cita ha sido confirmada en <strong>{business_name}</strong>.</p>
            <ul>
              <li><strong>Servicio:</strong> {service_name}</li>
              <li><strong>Fecha y hora:</strong> {starts_at_local}</li>
            </ul>
            <p>Si necesitas cancelar o reprogramar, contáctanos.</p>
            """,
        })
        return True
    except Exception as e:
        print(f"[EMAIL ERROR] {e}")
        return False
```

- [ ] **Step 3: Crear `backend/app/workers/tasks.py`**

```python
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import select
from zoneinfo import ZoneInfo
from app.workers.celery_app import celery_app
from app.core.config import settings
from app.models.booking import Booking
from app.models.service import Service
from app.models.tenant import Tenant
from app.models.notification import NotificationLog
from app.modules.notifications.email import send_booking_confirmation_email
from datetime import datetime, timezone

_engine = create_async_engine(settings.DATABASE_URL, pool_pre_ping=True)
_SessionLocal = async_sessionmaker(bind=_engine, class_=AsyncSession, expire_on_commit=False)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_booking_confirmation(self, booking_id: str):
    asyncio.run(_send_confirmation_async(self, booking_id))


async def _send_confirmation_async(task, booking_id: str):
    import uuid
    async with _SessionLocal() as db:
        booking_result = await db.execute(select(Booking).where(Booking.id == uuid.UUID(booking_id)))
        booking = booking_result.scalar_one_or_none()
        if not booking:
            return

        service_result = await db.execute(select(Service).where(Service.id == booking.service_id))
        service = service_result.scalar_one_or_none()

        tenant_result = await db.execute(select(Tenant).where(Tenant.id == booking.tenant_id))
        tenant = tenant_result.scalar_one_or_none()

        tz = ZoneInfo(tenant.timezone)
        starts_local = booking.starts_at.astimezone(tz).strftime("%d/%m/%Y %H:%M")

        success = send_booking_confirmation_email(
            to_email=booking.client_email,
            client_name=booking.client_name,
            business_name=tenant.name,
            service_name=service.name,
            starts_at_local=starts_local,
        )

        log = NotificationLog(
            booking_id=booking.id,
            notification_type="confirmation",
            channel="email",
            status="sent" if success else "failed",
            sent_at=datetime.now(timezone.utc) if success else None,
        )
        db.add(log)
        await db.commit()
```

- [ ] **Step 4: Commit**

```bash
git add backend/app/workers/ backend/app/modules/notifications/
git commit -m "feat: add Celery worker and email notification on booking confirmation"
```

---

## Task 17: App principal — main.py y router

**Files:**
- Create: `backend/app/api/v1/router.py`
- Create: `backend/app/main.py`

- [ ] **Step 1: Crear `backend/app/api/v1/router.py`**

```python
from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.admin.services import router as services_router
from app.api.v1.admin.staff import router as staff_router
from app.api.v1.admin.availability import router as availability_router
from app.api.v1.admin.bookings import router as admin_bookings_router
from app.api.v1.admin.dashboard import router as dashboard_router
from app.api.v1.public.slots import router as slots_router
from app.api.v1.public.booking import router as public_booking_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth_router)
api_router.include_router(services_router)
api_router.include_router(staff_router)
api_router.include_router(availability_router)
api_router.include_router(admin_bookings_router)
api_router.include_router(dashboard_router)
api_router.include_router(slots_router)
api_router.include_router(public_booking_router)
```

- [ ] **Step 2: Crear `backend/app/main.py`**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.core.config import settings
from app.api.v1.router import api_router

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="Reservas SaaS API",
    version="1.0.0",
    docs_url="/docs" if settings.ENVIRONMENT == "development" else None,
    redoc_url=None,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}
```

- [ ] **Step 3: Correr todos los tests**

```bash
cd backend
pytest tests/ -v --cov=app --cov-report=term-missing
```
Esperado: todos los tests PASS, cobertura > 70%.

- [ ] **Step 4: Levantar con Docker Compose y verificar**

```bash
cd C:\proyectos\reservas
docker compose up --build
```

Verificar en `http://localhost:8000/health`:
```json
{"status": "ok", "version": "1.0.0"}
```

Verificar docs en `http://localhost:8000/docs` — deben aparecer todos los endpoints.

- [ ] **Step 5: Commit final**

```bash
git add backend/app/main.py backend/app/api/v1/router.py
git commit -m "feat: assemble FastAPI app with all routers, CORS, rate limiting, and health check"
```

---

## RLS en PostgreSQL — Activar en producción

Después de la primera migración, ejecutar en la base de datos:

```sql
-- Habilitar RLS en todas las tablas multi-tenant
ALTER TABLE services ENABLE ROW LEVEL SECURITY;
ALTER TABLE staff_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE bookings ENABLE ROW LEVEL SECURITY;
ALTER TABLE availability_rules ENABLE ROW LEVEL SECURITY;
ALTER TABLE availability_exceptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE notification_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

-- Políticas de aislamiento por tenant
CREATE POLICY tenant_isolation ON services
  USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

CREATE POLICY tenant_isolation ON staff_members
  USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

CREATE POLICY tenant_isolation ON bookings
  USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

CREATE POLICY tenant_isolation ON users
  USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);
```

Añadir esto como migración manual en Alembic en `alembic/versions/` con `op.execute()`.
