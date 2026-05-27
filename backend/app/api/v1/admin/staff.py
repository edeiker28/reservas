import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, status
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
            StaffMember.deleted_at.is_(None),
        )
    )
    return result.scalars().all()


@router.post("", response_model=StaffOut, status_code=status.HTTP_201_CREATED)
async def create_staff(payload: StaffCreate, current_user: CurrentUser, db: DB):
    member = StaffMember(tenant_id=current_user.tenant_id, **payload.model_dump())
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member


@router.patch("/{staff_id}", response_model=StaffOut)
async def update_staff(staff_id: uuid.UUID, payload: StaffUpdate, current_user: CurrentUser, db: DB):
    result = await db.execute(
        select(StaffMember).where(
            StaffMember.id == staff_id,
            StaffMember.tenant_id == current_user.tenant_id,
            StaffMember.deleted_at.is_(None),
        )
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Empleado no encontrado")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(member, field, value)
    await db.commit()
    await db.refresh(member)
    return member


@router.delete("/{staff_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_staff(staff_id: uuid.UUID, current_user: CurrentUser, db: DB):
    result = await db.execute(
        select(StaffMember).where(
            StaffMember.id == staff_id,
            StaffMember.tenant_id == current_user.tenant_id,
            StaffMember.deleted_at.is_(None),
        )
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Empleado no encontrado")
    member.deleted_at = datetime.now(timezone.utc)
    await db.commit()
