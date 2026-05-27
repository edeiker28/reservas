from datetime import time, date
from sqlalchemy import String, Boolean, ForeignKey, Time, Date, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class AvailabilityRule(UUIDMixin, TimestampMixin, Base):
    """Horario recurrente: ej. Lunes 09:00-18:00"""
    __tablename__ = "availability_rules"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True
    )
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

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True
    )
    staff_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("staff_members.id"), nullable=False, index=True
    )
    exception_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    is_full_day: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    start_time: Mapped[time | None] = mapped_column(Time, nullable=True)
    end_time: Mapped[time | None] = mapped_column(Time, nullable=True)
    reason: Mapped[str | None] = mapped_column(String(200), nullable=True)
