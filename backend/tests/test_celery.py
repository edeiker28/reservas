def test_celery_task_importable():
    from app.workers.tasks import send_booking_confirmation
    assert callable(send_booking_confirmation)


def test_email_module_importable():
    from app.modules.notifications.email import send_booking_confirmation_email
    assert callable(send_booking_confirmation_email)


def test_email_skipped_without_api_key(monkeypatch):
    from app.core.config import settings
    from app.modules.notifications.email import send_booking_confirmation_email
    monkeypatch.setattr(settings, "RESEND_API_KEY", "")
    result = send_booking_confirmation_email(
        to_email="test@example.com",
        client_name="Test",
        business_name="Barbería",
        service_name="Corte",
        starts_at_local="01/06/2026 10:00",
    )
    assert result is True
