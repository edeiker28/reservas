import uuid
from fastapi import APIRouter, HTTPException, status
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
        select(StaffMember).where(
            StaffMember.id == staff_id,
            StaffMember.tenant_id == tenant_id,
            StaffMember.deleted_at.is_(None),
        )
    )
    staff = result.scalar_one_or_none()
    if not staff:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Empleado no encontrado")
    return staff


@router.get("/rules", response_model=list[AvailabilityRuleOut])
async def list_rules(staff_id: uuid.UUID, current_user: CurrentUser, db: DB):
    await set_rls_tenant(db, str(current_user.tenant_id))
    await _get_staff_or_404(staff_id, current_user.tenant_id, db)
    result = await db.execute(
        select(AvailabilityRule).where(AvailabilityRule.staff_id == staff_id)
    )
    return result.scalars().all()


@router.post("/rules", response_model=AvailabilityRuleOut, status_code=status.HTTP_201_CREATED)
async def create_rule(payload: AvailabilityRuleCreate, current_user: CurrentUser, db: DB):
    await set_rls_tenant(db, str(current_user.tenant_id))
    await _get_staff_or_404(payload.staff_id, current_user.tenant_id, db)
    rule = AvailabilityRule(
        tenant_id=current_user.tenant_id,
        **payload.model_dump(),
    )
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule


@router.delete("/rules/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_rule(rule_id: uuid.UUID, current_user: CurrentUser, db: DB):
    await set_rls_tenant(db, str(current_user.tenant_id))
    result = await db.execute(
        select(AvailabilityRule).where(
            AvailabilityRule.id == rule_id,
            AvailabilityRule.tenant_id == current_user.tenant_id,
        )
    )
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Regla no encontrada")
    await db.delete(rule)
    await db.commit()


@router.post("/exceptions", status_code=status.HTTP_201_CREATED)
async def create_exception(payload: AvailabilityExceptionCreate, current_user: CurrentUser, db: DB):
    await set_rls_tenant(db, str(current_user.tenant_id))
    await _get_staff_or_404(payload.staff_id, current_user.tenant_id, db)
    exc = AvailabilityException(
        tenant_id=current_user.tenant_id,
        **payload.model_dump(),
    )
    db.add(exc)
    await db.commit()
    return {"detail": "Excepción creada"}
