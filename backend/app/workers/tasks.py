import asyncio
import uuid
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import select
from app.workers.celery_app import celery_app
from app.core.config import settings
from app.models.booking import Booking
from app.models.service import Service
from app.models.tenant import Tenant
from app.models.notification import NotificationLog
from app.modules.notifications.email import send_booking_confirmation_email

_engine = create_async_engine(settings.DATABASE_URL, pool_pre_ping=True)
_SessionLocal = async_sessionmaker(bind=_engine, class_=AsyncSession, expire_on_commit=False)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_booking_confirmation(self, booking_id: str):
    asyncio.run(_send_confirmation_async(booking_id))


async def _send_confirmation_async(booking_id: str):
    async with _SessionLocal() as db:
        booking_result = await db.execute(
            select(Booking).where(Booking.id == uuid.UUID(booking_id))
        )
        booking = booking_result.scalar_one_or_none()
        if not booking:
            return

        service_result = await db.execute(
            select(Service).where(Service.id == booking.service_id)
        )
        service = service_result.scalar_one_or_none()

        tenant_result = await db.execute(
            select(Tenant).where(Tenant.id == booking.tenant_id)
        )
        tenant = tenant_result.scalar_one_or_none()

        if not service or not tenant:
            return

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
