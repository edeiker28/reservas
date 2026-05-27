import pytest


@pytest.mark.asyncio
async def test_list_bookings(client, auth_headers, db, tenant):
    from app.models.staff import StaffMember
    from app.models.service import Service
    from app.models.booking import Booking
    from datetime import datetime, timezone, timedelta

    staff = StaffMember(tenant_id=tenant.id, name="Staff")
    service = Service(tenant_id=tenant.id, name="Svc", duration_min=30, price=10000)
    db.add(staff)
    db.add(service)
    await db.commit()
    await db.refresh(staff)
    await db.refresh(service)

    booking = Booking(
        tenant_id=tenant.id,
        service_id=service.id,
        staff_id=staff.id,
        client_name="Test Client",
        client_email="client@test.com",
        starts_at=datetime.now(timezone.utc) + timedelta(hours=1),
        ends_at=datetime.now(timezone.utc) + timedelta(hours=2),
    )
    db.add(booking)
    await db.commit()

    response = await client.get("/api/v1/admin/bookings", headers=auth_headers)
    assert response.status_code == 200
    bookings = response.json()
    assert len(bookings) >= 1


@pytest.mark.asyncio
async def test_update_booking_status(client, auth_headers, db, tenant):
    from app.models.staff import StaffMember
    from app.models.service import Service
    from app.models.booking import Booking
    from datetime import datetime, timezone, timedelta

    staff = StaffMember(tenant_id=tenant.id, name="Staff2")
    service = Service(tenant_id=tenant.id, name="Svc2", duration_min=30, price=10000)
    db.add(staff)
    db.add(service)
    await db.commit()
    await db.refresh(staff)
    await db.refresh(service)

    booking = Booking(
        tenant_id=tenant.id,
        service_id=service.id,
        staff_id=staff.id,
        client_name="Client",
        client_email="c@test.com",
        starts_at=datetime.now(timezone.utc) + timedelta(hours=2),
        ends_at=datetime.now(timezone.utc) + timedelta(hours=3),
    )
    db.add(booking)
    await db.commit()
    await db.refresh(booking)

    response = await client.patch(
        f"/api/v1/admin/bookings/{booking.id}/status",
        json={"status": "cancelled"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


@pytest.mark.asyncio
async def test_dashboard_stats(client, auth_headers):
    response = await client.get("/api/v1/admin/dashboard/stats", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "total_bookings_this_month" in data
    assert "upcoming" in data
