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
            Service.deleted_at.is_(None),
        )
    )
    return result.scalars().all()


@router.post("", response_model=ServiceOut, status_code=status.HTTP_201_CREATED)
async def create_service(payload: ServiceCreate, current_user: CurrentUser, db: DB):
    service = Service(tenant_id=current_user.tenant_id, **payload.model_dump())
    db.add(service)
    await db.commit()
    await db.refresh(service)
    return service


@router.patch("/{service_id}", response_model=ServiceOut)
async def update_service(service_id: uuid.UUID, payload: ServiceUpdate, current_user: CurrentUser, db: DB):
    result = await db.execute(
        select(Service).where(
            Service.id == service_id,
            Service.tenant_id == current_user.tenant_id,
            Service.deleted_at.is_(None),
        )
    )
    service = result.scalar_one_or_none()
    if not service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Servicio no encontrado")

    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(service, field, value)
    await db.commit()
    await db.refresh(service)
    return service


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_service(service_id: uuid.UUID, current_user: CurrentUser, db: DB):
    result = await db.execute(
        select(Service).where(
            Service.id == service_id,
            Service.tenant_id == current_user.tenant_id,
            Service.deleted_at.is_(None),
        )
    )
    service = result.scalar_one_or_none()
    if not service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Servicio no encontrado")
    service.deleted_at = datetime.now(timezone.utc)
    await db.commit()
