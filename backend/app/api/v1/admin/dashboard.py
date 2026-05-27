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
        select(func.count()).select_from(Booking).where(
            Booking.tenant_id == current_user.tenant_id,
            Booking.deleted_at.is_(None),
            Booking.starts_at >= start_of_month,
            Booking.starts_at <= end_of_month,
        )
    )
    total_this_month = total_result.scalar()

    confirmed_result = await db.execute(
        select(func.count()).select_from(Booking).where(
            Booking.tenant_id == current_user.tenant_id,
            Booking.status == "confirmed",
            Booking.deleted_at.is_(None),
            Booking.starts_at >= start_of_month,
        )
    )
    confirmed = confirmed_result.scalar()

    upcoming_result = await db.execute(
        select(func.count()).select_from(Booking).where(
            Booking.tenant_id == current_user.tenant_id,
            Booking.status.in_(["confirmed"]),
            Booking.starts_at >= now,
            Booking.deleted_at.is_(None),
        )
    )
    upcoming = upcoming_result.scalar()

    return {
        "total_bookings_this_month": total_this_month,
        "confirmed_this_month": confirmed,
        "upcoming": upcoming,
        "month": now.strftime("%B %Y"),
    }
