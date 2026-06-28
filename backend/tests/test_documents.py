import pytest

pytestmark = pytest.mark.django_db


def _upload(client, filename="t.txt", title="My doc"):
    from django.core.files.uploadedfile import SimpleUploadedFile

    f = SimpleUploadedFile(filename, b"payload-bytes", content_type="text/plain")
    return client.post(
        "/api/documents/",
        {"title": title, "description": "desc", "file": f},
        format="multipart",
    )


def test_upload_requires_auth(api_client):
    resp = _upload(api_client)
    assert resp.status_code == 401


def test_employee_can_upload(employee_client):
    resp = _upload(employee_client, title="Resume")
    assert resp.status_code == 201, resp.content
    body = resp.json()
    assert body["title"] == "Resume"
    assert body["original_name"] == "t.txt"
    assert body["size"] > 0


def test_employee_sees_only_own_documents(employee_client, employee_other_client):
    r1 = _upload(employee_client, title="alice-doc")
    r2 = _upload(employee_other_client, title="bob-doc")
    assert r1.status_code == 201 and r2.status_code == 201

    listing = employee_client.get("/api/documents/")
    assert listing.status_code == 200
    data = listing.json()
    items = data["results"] if isinstance(data, dict) and "results" in data else data
    titles = [d["title"] for d in items]
    assert "alice-doc" in titles
    assert "bob-doc" not in titles


def test_admin_sees_all_documents(employee_client, employee_other_client, admin_client):
    _upload(employee_client, title="alice-doc")
    _upload(employee_other_client, title="bob-doc")

    listing = admin_client.get("/api/documents/")
    assert listing.status_code == 200
    data = listing.json()
    items = data["results"] if isinstance(data, dict) and "results" in data else data
    titles = [d["title"] for d in items]
    assert "alice-doc" in titles
    assert "bob-doc" in titles


def test_employee_cannot_access_other_users_document(employee_client, employee_other_client):
    resp = _upload(employee_other_client, title="bob-doc")
    doc_id = resp.json()["id"]
    forbidden = employee_client.get(f"/api/documents/{doc_id}/")
    assert forbidden.status_code in (403, 404)


def test_admin_can_access_any_document(employee_client, admin_client):
    resp = _upload(employee_client, title="alice-doc")
    doc_id = resp.json()["id"]
    ok = admin_client.get(f"/api/documents/{doc_id}/")
    assert ok.status_code == 200
    assert ok.json()["title"] == "alice-doc"


def test_owner_can_download(employee_client):
    resp = _upload(employee_client, title="dl")
    doc_id = resp.json()["id"]
    dl = employee_client.get(f"/api/documents/{doc_id}/download/")
    assert dl.status_code == 200
    content = b"".join(dl.streaming_content) if hasattr(dl, "streaming_content") else dl.content
    assert content == b"payload-bytes"


def test_non_owner_cannot_download(employee_client, employee_other_client):
    resp = _upload(employee_other_client, title="x")
    doc_id = resp.json()["id"]
    dl = employee_client.get(f"/api/documents/{doc_id}/download/")
    assert dl.status_code in (403, 404)


def test_owner_can_delete(employee_client):
    resp = _upload(employee_client, title="todelete")
    doc_id = resp.json()["id"]
    d = employee_client.delete(f"/api/documents/{doc_id}/")
    assert d.status_code == 204
    g = employee_client.get(f"/api/documents/{doc_id}/")
    assert g.status_code == 404


def test_admin_can_delete_any(employee_client, admin_client):
    resp = _upload(employee_client, title="todelete2")
    doc_id = resp.json()["id"]
    d = admin_client.delete(f"/api/documents/{doc_id}/")
    assert d.status_code == 204
