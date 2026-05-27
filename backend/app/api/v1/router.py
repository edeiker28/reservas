from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.admin.services import router as services_router
from app.api.v1.admin.staff import router as staff_router
from app.api.v1.admin.availability import router as availability_router
from app.api.v1.admin.bookings import router as admin_bookings_router
from app.api.v1.admin.dashboard import router as dashboard_router
from app.api.v1.public.slots import router as slots_router
from app.api.v1.public.booking import router as public_booking_router
from app.api.v1.public.services import router as public_services_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(services_router)
api_router.include_router(staff_router)
api_router.include_router(availability_router)
api_router.include_router(admin_bookings_router)
api_router.include_router(dashboard_router)
api_router.include_router(slots_router)
api_router.include_router(public_booking_router)
api_router.include_router(public_services_router)
