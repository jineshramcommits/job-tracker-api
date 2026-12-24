import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture()
def client():
    return TestClient(app)


def auth_headers(client, email="jinesh@example.com", password="password123"):
    client.post("/auth/register", json={"email": email, "password": password})
    response = client.post("/auth/login", data={"username": email, "password": password})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    assert client.get("/health").json() == {"status": "healthy"}


def test_register_and_login(client):
    headers = auth_headers(client)
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "jinesh@example.com"


def test_duplicate_email_rejected(client):
    payload = {"email": "a@example.com", "password": "password123"}
    assert client.post("/auth/register", json=payload).status_code == 201
    assert client.post("/auth/register", json=payload).status_code == 400


def test_wrong_password_rejected(client):
    client.post("/auth/register", json={"email": "a@example.com", "password": "password123"})
    response = client.post(
        "/auth/login", data={"username": "a@example.com", "password": "wrong-password"}
    )
    assert response.status_code == 401


def test_unauthenticated_access_rejected(client):
    assert client.get("/applications").status_code == 401


def test_application_crud_flow(client):
    headers = auth_headers(client)
    created = client.post(
        "/applications",
        headers=headers,
        json={
            "company": "Sprout Knowledge Solutions",
            "role": "Python Backend Developer",
            "location": "Chennai",
            "salary_min_lpa": 3,
            "salary_max_lpa": 7,
        },
    )
    assert created.status_code == 201
    app_id = created.json()["id"]
    assert created.json()["status"] == "applied"

    updated = client.patch(
        f"/applications/{app_id}", headers=headers, json={"status": "interview"}
    )
    assert updated.json()["status"] == "interview"

    listed = client.get("/applications", headers=headers, params={"status": "interview"})
    assert len(listed.json()) == 1

    searched = client.get("/applications", headers=headers, params={"search": "sprout"})
    assert len(searched.json()) == 1

    assert client.delete(f"/applications/{app_id}", headers=headers).status_code == 204
    assert client.get(f"/applications/{app_id}", headers=headers).status_code == 404


def test_users_cannot_see_each_others_applications(client):
    headers_a = auth_headers(client, email="a@example.com")
    headers_b = auth_headers(client, email="b@example.com")
    created = client.post(
        "/applications", headers=headers_a, json={"company": "Acme", "role": "Developer"}
    )
    app_id = created.json()["id"]
    assert client.get(f"/applications/{app_id}", headers=headers_b).status_code == 404
    assert client.get("/applications", headers=headers_b).json() == []


def test_stats(client):
    headers = auth_headers(client)
    for status_value in ["applied", "applied", "interview", "offer"]:
        client.post(
            "/applications",
            headers=headers,
            json={"company": "Acme", "role": "Developer", "status": status_value},
        )
    stats = client.get("/applications/stats", headers=headers).json()
    assert stats["total_applications"] == 4
    assert stats["by_status"]["applied"] == 2
    assert stats["response_rate_percent"] == 50.0
    assert stats["offers"] == 1
