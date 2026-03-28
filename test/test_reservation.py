from fastapi.testclient import TestClient
from app.main import app
from test.test_auth import cleanup
from datetime import datetime, timedelta

client = TestClient(app)

def test_reservation():
    cleanup()
    reg_resp = client.post("/auth/register", json = {
        "email": "U1@example.com",
        "username": "U1",
        "password": "secret"
    })
    assert reg_resp.status_code == 200, f"Register failed: {reg_resp.text}"

    login_response = client.post("/auth/login", data = {
        "username": "U1@example.com",
        "password": "secret"
    })
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    resource_response = client.post("/resources/", json={
        "name":"Meeting Room",
        "capacity": 12
    }, headers = headers)
    assert resource_response.status_code == 200, f"Resource creation failed: {resource_response.text}"
    resource_id = resource_response.json().get("id")
    assert resource_id is not None, "No id in response"

    get_response = client.get(f"/resources/{resource_id}")
    assert get_response.status_code == 200, f"Resource {resource_id} not accessible: {get_response.text}"
    print("Resource found", get_response.json())

    start = datetime.now() + timedelta(days=1)
    end = start + timedelta(hours=2)
    reservation_data = {
        "resource_id": resource_id,
        "start_date": start.isoformat(),
        "end_date": end.isoformat()
    }
    print("Reservation data:", reservation_data)

    resp = client.post("/reservation/", json=reservation_data, headers=headers)
    print("Reservation response status:", resp.status_code)
    print("Reservation response body:", resp.text)

    assert resp.status_code == 200, f"Reservation failed: {resp.text}"


def test_create_reservation_overlap():
    cleanup()
    client.post("/auth/register", json={
        "email": "overlap@example.com",
        "username": "overlapuser",
        "password": "pass"
    })
    login_resp = client.post("/auth/login", data={
        "username": "overlap@example.com",
        "password": "pass"
    })
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    resource_resp = client.post("/resources/", json={
        "name": "Overlap Room",
        "capacity": 4
    }, headers=headers)
    resource_id = resource_resp.json()["id"]

    # первая бронь
    start1 = datetime.now() + timedelta(days=2)
    end1 = start1 + timedelta(hours=2)
    client.post("/reservation/", json={
        "resource_id": resource_id,
        "start_date": start1.isoformat(),
        "end_date": end1.isoformat()
    }, headers=headers)

    # вторая бронь с пересечением
    start2 = start1 + timedelta(hours=1)
    end2 = start2 + timedelta(hours=2)
    response = client.post("/reservation/", json={
        "resource_id": resource_id,
        "start_date": start2.isoformat(),
        "end_date": end2.isoformat()
    }, headers=headers)
    assert response.status_code == 409
    assert "already booked" in response.text