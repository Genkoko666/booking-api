from fastapi.testclient import TestClient
from app.main import app
from test.test_auth import cleanup

client = TestClient(app)

def test_create_resource():
    cleanup()
    client.post("/auth/register", json={
        "email": "test@example.com",
        "username": "test",
        "password": "secret"
    })
    log_response = client.post("/auth/login", data={
        "username": "test@example.com",
        "password": "secret"
    })
    token = log_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post("/resources/", json = {
        "name": "Conference Room",
        "capacity": "10",
    }, headers = headers)

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Conference Room"
    assert data["capacity"] == 10
    assert "id" in data

def test_get_resource():
    cleanup()
    client.post("/auth/register", json={
        "email": "u@example.com",
        "username": "u",
        "password": "secret"
    })

    login_response = client.post("/auth/login", data={
        "username": "u@example.com",
        "password": "secret"
    })

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    client.post("/resources/", json = {
        "name": "Conference Room",
        "capacity": "5"},headers = headers
    )
    response = client.get("/resources/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["name"] == "Conference Room"