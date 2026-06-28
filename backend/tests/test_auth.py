import pytest

pytestmark = pytest.mark.django_db


def test_register_creates_employee(api_client):
    resp = api_client.post(
        "/api/auth/register/",
        {
            "username": "newuser",
            "password": "SuperSecret1",
            "email": "n@example.com",
        },
        format="json",
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["username"] == "newuser"
    assert body["role"] == "employee"


def test_register_cannot_self_assign_admin(api_client):
    resp = api_client.post(
        "/api/auth/register/",
        {
            "username": "hacker",
            "password": "SuperSecret1",
            "role": "admin",
        },
        format="json",
    )
    assert resp.status_code == 201
    assert resp.json()["role"] == "employee"


def test_token_obtain(api_client, employee):
    resp = api_client.post(
        "/api/auth/token/",
        {"username": employee.username, "password": "Password123!"},
        format="json",
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "access" in body and "refresh" in body


def test_me_endpoint_requires_auth(api_client):
    resp = api_client.get("/api/auth/me/")
    assert resp.status_code == 401


def test_me_endpoint_returns_user(employee_client, employee):
    resp = employee_client.get("/api/auth/me/")
    assert resp.status_code == 200
    assert resp.json()["username"] == employee.username
