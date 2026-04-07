"""
Tests básicos para TaskFlow API.
Corre con: pytest tests/ -v
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from app.core.database import Base, get_db

# ── BD en memoria para tests ───────────────────────────────────────────────────
TEST_DB_URL = "sqlite:///./test_taskflow.db"
engine      = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSession  = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)

# ── Helpers ────────────────────────────────────────────────────────────────────
def register_and_login(username="testuser", password="Password123"):
    client.post("/auth/register", json={
        "username": username, "email": f"{username}@test.com", "password": password
    })
    resp = client.post("/auth/login", json={"username": username, "password": password})
    return resp.json()["access_token"]


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


# ── Tests: Health ──────────────────────────────────────────────────────────────
def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


# ── Tests: Auth ────────────────────────────────────────────────────────────────
def test_register_success():
    r = client.post("/auth/register", json={
        "username": "alan_mendez",
        "email": "alan@example.com",
        "password": "SecurePass1",
    })
    assert r.status_code == 201
    assert r.json()["username"] == "alan_mendez"


def test_register_duplicate_username():
    payload = {"username": "dupuser", "email": "dup@test.com", "password": "Pass1234"}
    client.post("/auth/register", json=payload)
    r = client.post("/auth/register", json={**payload, "email": "other@test.com"})
    assert r.status_code == 409


def test_login_success():
    token = register_and_login()
    assert token is not None and len(token) > 10


def test_login_wrong_password():
    register_and_login("userX", "Password123")
    r = client.post("/auth/login", json={"username": "userX", "password": "wrongpass"})
    assert r.status_code == 401


def test_me_authenticated():
    token = register_and_login("meuser")
    r = client.get("/auth/me", headers=auth_headers(token))
    assert r.status_code == 200
    assert r.json()["username"] == "meuser"


def test_me_unauthenticated():
    r = client.get("/auth/me")
    assert r.status_code == 403


# ── Tests: Tasks ───────────────────────────────────────────────────────────────
def test_create_task():
    token = register_and_login("taskowner")
    r = client.post("/tasks/", headers=auth_headers(token), json={
        "title": "Mi primera tarea",
        "priority": "high",
        "category": "trabajo",
    })
    assert r.status_code == 201
    assert r.json()["title"] == "Mi primera tarea"
    assert r.json()["status"] == "pending"


def test_list_tasks():
    token = register_and_login("lister")
    headers = auth_headers(token)
    client.post("/tasks/", headers=headers, json={"title": "Tarea A"})
    client.post("/tasks/", headers=headers, json={"title": "Tarea B"})
    r = client.get("/tasks/", headers=headers)
    assert r.status_code == 200
    assert r.json()["total"] == 2


def test_update_task_status():
    token = register_and_login("updater")
    headers = auth_headers(token)
    task_id = client.post("/tasks/", headers=headers, json={"title": "Actualizar"}).json()["id"]
    r = client.put(f"/tasks/{task_id}", headers=headers, json={"status": "done"})
    assert r.status_code == 200
    assert r.json()["status"] == "done"


def test_delete_task():
    token = register_and_login("deleter")
    headers = auth_headers(token)
    task_id = client.post("/tasks/", headers=headers, json={"title": "Borrar"}).json()["id"]
    r = client.delete(f"/tasks/{task_id}", headers=headers)
    assert r.status_code == 204
    r2 = client.get(f"/tasks/{task_id}", headers=headers)
    assert r2.status_code == 404


def test_task_isolation():
    """Un usuario no puede ver las tareas de otro."""
    token1 = register_and_login("user1")
    token2 = register_and_login("user2")
    task_id = client.post("/tasks/", headers=auth_headers(token1), json={"title": "Privada"}).json()["id"]
    r = client.get(f"/tasks/{task_id}", headers=auth_headers(token2))
    assert r.status_code == 404


def test_stats():
    token = register_and_login("statsuser")
    headers = auth_headers(token)
    client.post("/tasks/", headers=headers, json={"title": "T1", "priority": "high"})
    client.post("/tasks/", headers=headers, json={"title": "T2", "priority": "low"})
    r = client.get("/tasks/stats", headers=headers)
    assert r.status_code == 200
    assert r.json()["total"] == 2
    assert r.json()["pending"] == 2
