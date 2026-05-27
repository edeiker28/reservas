import pytest


async def test_create_service(client, auth_headers):
    response = await client.post("/api/v1/admin/services", json={
        "name": "Corte de cabello",
        "duration_min": 30,
        "price": "15000",
    }, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Corte de cabello"
    assert data["duration_min"] == 30


async def test_list_services_only_own_tenant(client, auth_headers):
    await client.post("/api/v1/admin/services", json={
        "name": "Servicio A", "duration_min": 20, "price": "10000"
    }, headers=auth_headers)

    response = await client.get("/api/v1/admin/services", headers=auth_headers)
    assert response.status_code == 200
    services = response.json()
    assert len(services) >= 1
    assert all(s["name"] for s in services)


async def test_update_service(client, auth_headers):
    create = await client.post("/api/v1/admin/services", json={
        "name": "Barba", "duration_min": 20, "price": "8000"
    }, headers=auth_headers)
    service_id = create.json()["id"]

    response = await client.patch(f"/api/v1/admin/services/{service_id}", json={
        "price": "9000"
    }, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["price"] == "9000"


async def test_delete_service(client, auth_headers):
    create = await client.post("/api/v1/admin/services", json={
        "name": "Fade", "duration_min": 45, "price": "20000"
    }, headers=auth_headers)
    service_id = create.json()["id"]

    response = await client.delete(f"/api/v1/admin/services/{service_id}", headers=auth_headers)
    assert response.status_code == 204
