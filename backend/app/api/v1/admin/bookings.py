import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from app.core.dependencies import CurrentUser, DB
from app.core.database import set_rls_tenant
from app.models.booking import Booking, BookingStatusLog
from app.schemas.booking import BookingOut, BookingStatusUpdate

router = APIRouter(prefix="/admin/bookings", tags=["admin-bookings"])


@router.get("", response_model=list[BookingOut])
async def list_bookings(
    current_user: CurrentUser,
    db: DB,
    booking_status: str | None = None,
):
    await set_rls_tenant(db, str(current_user.tenant_id))
    query = select(Booking).where(
        Booking.tenant_id == current_user.tenant_id,
        Booking.deleted_at.is_(None),
    )
    if booking_status:
        query = query.where(Booking.status == booking_status)
    result = await db.execute(query.order_by(Booking.starts_at.desc()))
    return result.scalars().all()


@router.patch("/{booking_id}/status", response_model=BookingOut)
async def update_booking_status(
    booking_id: uuid.UUID,
    payload: BookingStatusUpdate,
    current_user: CurrentUser,
    db: DB,
):
    await set_rls_tenant(db, str(current_user.tenant_id))
    result = await db.execute(
        select(Booking).where(
            Booking.id == booking_id,
            Booking.tenant_id == current_user.tenant_id,
            Booking.deleted_at.is_(None),
        )
    )
    booking = result.scalar_one_or_none()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reserva no encontrada")

    log = BookingStatusLog(
        tenant_id=current_user.tenant_id,
        booking_id=booking.id,
        old_status=booking.status,
        new_status=payload.status,
        changed_by=current_user.email,
        changed_at=datetime.now(timezone.utc),
    )
    db.add(log)
    booking.status = payload.status
    if payload.notes is not None:
        booking.notes = payload.notes
    await db.commit()
    await db.refresh(booking)
    return booking
