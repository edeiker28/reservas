from datetime import date, timedelta
from fastapi import APIRouter, Query, HTTPException, Depends
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from zoneinfo import ZoneInfo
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
        select(Service).where(
            Service.id == service_id,
            Service.tenant_id == tenant.id,
            Service.is_active.is_(True),
            Service.deleted_at.is_(None),
        )
    )
    service = service_result.scalar_one_or_none()
    if not service:
        raise HTTPException(status_code=404, detail="Servicio no encontrado")

    staff_filters = [
        StaffMember.tenant_id == tenant.id,
        StaffMember.is_active.is_(True),
        StaffMember.deleted_at.is_(None),
    ]
    if staff_id:
        staff_filters.append(StaffMember.id == staff_id)

    staff_result = await db.execute(select(StaffMember).where(*staff_filters))
    staff_list = staff_result.scalars().all()

    tz = ZoneInfo(tenant.timezone)
    engine = AvailabilityEngine(timezone_str=tenant.timezone, duration_min=service.duration_min)
    all_slots: list[SlotOut] = []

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
                Booking.deleted_at.is_(None),
                Booking.status.notin_(["cancelled"]),
            )
        )
        existing_bookings = [
            b for b in bookings_result.scalars().all()
            if b.starts_at.date() == target_date
        ]

        slots_utc = engine.compute_slots(target_date, rules, existing_bookings, exceptions)

        for slot_start in slots_utc:
            slot_end = slot_start + timedelta(minutes=service.duration_min)
            all_slots.append(SlotOut(
                staff_id=staff_member.id,
                staff_name=staff_member.name,
                starts_at=slot_start.astimezone(tz).isoformat(),
                ends_at=slot_end.astimezone(tz).isoformat(),
            ))

    return all_slots
