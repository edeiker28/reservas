# Importar aquí para que Alembic detecte todos los modelos
from app.models.tenant import Tenant  # noqa
from app.models.user import User  # noqa
from app.models.service import Service  # noqa
from app.models.staff import StaffMember  # noqa
from app.models.availability import AvailabilityRule, AvailabilityException  # noqa
from app.models.booking import Booking, BookingStatusLog  # noqa
from app.models.notification import NotificationLog  # noqa
