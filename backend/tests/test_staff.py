import pytest


@pytest.mark.asyncio
async def test_create_staff(client, auth_headers):
    response = await client.post("/api/v1/admin/staff", json={
        "name": "Pedro González",
        "email": "pedro@barberia.com",
    }, headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["name"] == "Pedro González"


@pytest.mark.asyncio
async def test_list_staff(client, auth_headers):
    await client.post("/api/v1/admin/staff", json={"name": "Luis"}, headers=auth_headers)
    response = await client.get("/api/v1/admin/staff", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) >= 1


@pytest.mark.asyncio
async def test_update_staff(client, auth_headers):
    create = await client.post("/api/v1/admin/staff", json={"name": "Carlos"}, headers=auth_headers)
    staff_id = create.json()["id"]
    response = await client.patch(f"/api/v1/admin/staff/{staff_id}", json={"name": "Carlos M."}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Carlos M."


@pytest.mark.asyncio
async def test_delete_staff(client, auth_headers):
    create = await client.post("/api/v1/admin/staff", json={"name": "Temporal"}, headers=auth_headers)
    staff_id = create.json()["id"]
    response = await client.delete(f"/api/v1/admin/staff/{staff_id}", headers=auth_headers)
    assert response.status_code == 204
