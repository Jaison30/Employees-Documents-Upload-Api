import io

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def employee(db):
    return User.objects.create_user(
        username="alice",
        password="Password123!",
        email="alice@example.com",
        role=User.Role.EMPLOYEE,
    )


@pytest.fixture
def employee_other(db):
    return User.objects.create_user(
        username="bob",
        password="Password123!",
        email="bob@example.com",
        role=User.Role.EMPLOYEE,
    )


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        username="admin",
        password="Password123!",
        email="admin@example.com",
        role=User.Role.ADMIN,
        is_staff=True,
    )


def _authenticate(client, user):
    resp = client.post(
        "/api/auth/token/",
        {"username": user.username, "password": "Password123!"},
        format="json",
    )
    assert resp.status_code == 200, resp.content
    token = resp.json()["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client


@pytest.fixture
def employee_client(api_client, employee):
    return _authenticate(api_client, employee)


@pytest.fixture
def employee_other_client(employee_other):
    return _authenticate(APIClient(), employee_other)


@pytest.fixture
def admin_client(admin_user):
    return _authenticate(APIClient(), admin_user)


@pytest.fixture
def sample_file():
    return SimpleUploadedFile(
        "hello.txt", b"hello world", content_type="text/plain"
    )


@pytest.fixture
def make_file():
    def _make(name="file.txt", content=b"data", content_type="text/plain"):
        return SimpleUploadedFile(name, content, content_type=content_type)

    return _make
