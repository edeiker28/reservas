from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.admin.services import router as services_router
from app.api.v1.admin.staff import router as staff_router
from app.api.v1.admin.availability import router as availability_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(services_router)
api_router.include_router(staff_router)
api_router.include_router(availability_router)
