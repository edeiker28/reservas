from datetime import timezone
from zoneinfo import ZoneInfo
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta
from app.core.database import get_db, set_rls_tenant
from app.core.dependencies import get_tenant_by_slug
from app.models.service import Service
from app.models.staff import StaffMember
from app.models.booking import Booking
from app.schemas.booking import BookingCreate, BookingOut

router = APIRouter(prefix="/public", tags=["public-booking"])


@router.post("/{slug}/bookings", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
async def create_booking(slug: str, payload: BookingCreate, db: AsyncSession = Depends(get_db)):
    tenant = await get_tenant_by_slug(slug, db)
    await set_rls_tenant(db, str(tenant.id))

    svc_result = await db.execute(
        select(Service).where(
            Service.id == payload.service_id,
            Service.tenant_id == tenant.id,
            Service.is_active.is_(True),
            Service.deleted_at.is_(None),
        )
    )
    service = svc_result.scalar_one_or_none()
    if not service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Servicio no encontrado")

    staff_result = await db.execute(
        select(StaffMember).where(
            StaffMember.id == payload.staff_id,
            StaffMember.tenant_id == tenant.id,
            StaffMember.is_active.is_(True),
            StaffMember.deleted_at.is_(None),
        )
    )
    if not staff_result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Empleado no encontrado")

    # Convert local business time to UTC
    tz = ZoneInfo(tenant.timezone)
    starts_at = payload.starts_at
    if starts_at.tzinfo is None:
        # Naive datetime: interpret as local business time
        starts_utc = starts_at.replace(tzinfo=tz).astimezone(timezone.utc)
    else:
        starts_utc = starts_at.astimezone(timezone.utc)
    ends_utc = starts_utc + timedelta(minutes=service.duration_min)

    # Advisory lock + availability check in atomic transaction
    async with db.begin_nested():
        lock_key = hash(f"{payload.staff_id}{starts_utc.isoformat()}") % (2**31)
        await db.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": lock_key})

        conflict_result = await db.execute(
            select(Booking).where(
                Booking.staff_id == payload.staff_id,
                Booking.deleted_at.is_(None),
                Booking.status.notin_(["cancelled"]),
                Booking.starts_at < ends_utc,
                Booking.ends_at > starts_utc,
            )
        )
        if conflict_result.scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El horario ya está reservado")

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

    # Fire confirmation email asynchronously
    try:
        from app.workers.tasks import send_booking_confirmation
        send_booking_confirmation.delay(str(booking.id))
    except Exception:
        pass  # Don't fail the booking if Celery is unavailable

    return booking
