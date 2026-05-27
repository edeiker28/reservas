import uuid
from datetime import datetime, timezone, timedelta


async def _setup_tenant_data(db, tenant):
    """Helper: creates service and staff with Monday schedule."""
    from app.models.staff import StaffMember
    from app.models.service import Service
    from app.models.availability import AvailabilityRule
    from datetime import time

    staff = StaffMember(tenant_id=tenant.id, name="Barbero Test")
    service = Service(tenant_id=tenant.id, name="Corte", duration_min=30, price=15000)
    db.add(staff)
    db.add(service)
    await db.commit()
    await db.refresh(staff)
    await db.refresh(service)

    rule = AvailabilityRule(
        tenant_id=tenant.id,
        staff_id=staff.id,
        day_of_week=0,  # Monday
        start_time=time(9, 0),
        end_time=time(18, 0),
    )
    db.add(rule)
    await db.commit()
    return staff, service


async def test_create_booking_succeeds(client, db, tenant):
    staff, service = await _setup_tenant_data(db, tenant)

    response = await client.post(f"/api/v1/public/{tenant.slug}/bookings", json={
        "service_id": str(service.id),
        "staff_id": str(staff.id),
        "starts_at": "2026-06-01T10:00:00",
        "client_name": "Juan Pérez",
        "client_email": "juan@example.com",
        "client_phone": "3001234567",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "confirmed"
    assert data["client_name"] == "Juan Pérez"


async def test_double_booking_same_slot_fails(client, db, tenant):
    staff, service = await _setup_tenant_data(db, tenant)
    payload = {
        "service_id": str(service.id),
        "staff_id": str(staff.id),
        "starts_at": "2026-06-01T11:00:00",
        "client_name": "María López",
        "client_email": "maria@example.com",
    }
    r1 = await client.post(f"/api/v1/public/{tenant.slug}/bookings", json=payload)
    r2 = await client.post(f"/api/v1/public/{tenant.slug}/bookings", json={
        **payload,
        "client_name": "Ana García",
        "client_email": "ana@example.com",
    })

    assert r1.status_code == 201
    assert r2.status_code == 409


async def test_booking_nonexistent_slug_fails(client):
    response = await client.post("/api/v1/public/negocio-inexistente/bookings", json={
        "service_id": str(uuid.uuid4()),
        "staff_id": str(uuid.uuid4()),
        "starts_at": "2026-06-01T10:00:00",
        "client_name": "Test",
        "client_email": "test@example.com",
    })
    assert response.status_code == 404
