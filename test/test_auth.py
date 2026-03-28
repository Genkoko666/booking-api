from fastapi.testclient import TestClient
from app.main import app
from app.database.database import SessionLocal
from app.models.models import User

client = TestClient(app)

def cleanup():
    db = SessionLocal()
    db.query(User).delete()
    db.commit()
    db.close()


def test_register():
    cleanup()
    response = client.post("/auth/register", json={
        "email": "test@example.com",
        "username": "testuser",
        "password": "secret"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["username"] == "testuser"
    assert "id" in data

def test_register_duplicate_email():
    cleanup()
    client.post("/auth/register", json={
        "email": "duplicate@example.com",
        "username": "user1",
        "password": "secret"
    })

    response = client.post("/auth/register", json={
        "email": "duplicate@example.com",
        "username": "user1",
        "password": "secret"
    })
    assert response.status_code == 409
    assert "Email already registered" in response.text

def test_login():
    cleanup()

    client.post("/auth/register", json={
        "email": "user2@example.com",
        "username": "user2",
        "password": "secret"
    })

    response = client.post("/auth/login", data={
        "username": "user2@example.com",
        "password": "secret"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"

def test_login_wrong_password():
    cleanup()
    client.post("/auth/register", json={
        "email": "user2@example.com",
        "username": "user2",
        "password": "secret"

    })

    response = client.post("/auth/login", data={
        "username": "user2@example.com",
        "password": "incorrect"
    })
    assert response.status_code == 401