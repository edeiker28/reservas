from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db, set_rls_tenant
from app.core.dependencies import get_tenant_by_slug
from app.models.service import Service
from app.schemas.service import ServiceOut

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/{slug}/services", response_model=list[ServiceOut])
async def list_public_services(slug: str, db: AsyncSession = Depends(get_db)):
    tenant = await get_tenant_by_slug(slug, db)
    await set_rls_tenant(db, str(tenant.id))
    result = await db.execute(
        select(Service).where(
            Service.tenant_id == tenant.id,
            Service.is_active.is_(True),
            Service.deleted_at.is_(None),
        )
    )
    return result.scalars().all()
