import resend
from app.core.config import settings

resend.api_key = settings.RESEND_API_KEY


def send_booking_confirmation_email(
    to_email: str,
    client_name: str,
    business_name: str,
    service_name: str,
    starts_at_local: str,
) -> bool:
    if not settings.RESEND_API_KEY:
        print(f"[EMAIL SKIPPED - no API key] To: {to_email}, {service_name} at {starts_at_local}")
        return True

    try:
        resend.Emails.send({
            "from": settings.FROM_EMAIL,
            "to": to_email,
            "subject": f"Confirmación de cita — {business_name}",
            "html": (
                f"<h2>Tu cita está confirmada</h2>"
                f"<p>Hola <strong>{client_name}</strong>,</p>"
                f"<p>Tu cita en <strong>{business_name}</strong> está confirmada.</p>"
                f"<ul>"
                f"<li><strong>Servicio:</strong> {service_name}</li>"
                f"<li><strong>Fecha y hora:</strong> {starts_at_local}</li>"
                f"</ul>"
                f"<p>Si necesitas cancelar, contáctanos.</p>"
            ),
        })
        return True
    except Exception as e:
        print(f"[EMAIL ERROR] {e}")
        return False
