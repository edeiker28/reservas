import pytest


async def test_create_availability_rule(client, auth_headers, db, tenant):
    from app.models.staff import StaffMember
    staff = StaffMember(tenant_id=tenant.id, name="Pedro")
    db.add(staff)
    await db.commit()
    await db.refresh(staff)

    response = await client.post("/api/v1/admin/availability/rules", json={
        "staff_id": str(staff.id),
        "day_of_week": 0,
        "start_time": "09:00:00",
        "end_time": "18:00:00",
    }, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["day_of_week"] == 0
    assert data["start_time"] == "09:00:00"


async def test_list_availability_rules(client, auth_headers, db, tenant):
    from app.models.staff import StaffMember
    staff = StaffMember(tenant_id=tenant.id, name="Luis")
    db.add(staff)
    await db.commit()
    await db.refresh(staff)

    await client.post("/api/v1/admin/availability/rules", json={
        "staff_id": str(staff.id),
        "day_of_week": 1,
        "start_time": "08:00:00",
        "end_time": "17:00:00",
    }, headers=auth_headers)

    response = await client.get(f"/api/v1/admin/availability/rules?staff_id={staff.id}", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 1


async def test_delete_availability_rule(client, auth_headers, db, tenant):
    from app.models.staff import StaffMember
    staff = StaffMember(tenant_id=tenant.id, name="Ana")
    db.add(staff)
    await db.commit()
    await db.refresh(staff)

    create = await client.post("/api/v1/admin/availability/rules", json={
        "staff_id": str(staff.id),
        "day_of_week": 2,
        "start_time": "10:00:00",
        "end_time": "16:00:00",
    }, headers=auth_headers)
    rule_id = create.json()["id"]

    response = await client.delete(f"/api/v1/admin/availability/rules/{rule_id}", headers=auth_headers)
    assert response.status_code == 204
