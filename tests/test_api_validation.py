import io
import uuid

import pytest
from fastapi.testclient import TestClient

from src.api.server import app

client = TestClient(app)


@pytest.fixture
def uploaded_id():
    resp = client.post(
        "/api/upload", files={"file": ("a.png", io.BytesIO(b"x"), "image/png")}
    )
    assert resp.status_code == 200
    return resp.json()["file_id"]


@pytest.mark.parametrize("params", ["[1, 2]", "5", "null", '"text"'])
def test_simulate_ignores_non_object_params(params):
    resp = client.post(
        "/api/simulate", data={"damage_type": "impact", "params": params}
    )
    assert resp.status_code == 200
    assert resp.json()["frame_count"] > 0


@pytest.mark.parametrize("file_id", ["*", "../README", "?", "not-a-uuid"])
def test_reconstruct_rejects_non_uuid_file_id(uploaded_id, file_id):
    resp = client.post("/api/reconstruct", data={"file_id": file_id})
    assert resp.status_code == 404


def test_reconstruct_unknown_uuid_is_404(uploaded_id):
    resp = client.post("/api/reconstruct", data={"file_id": str(uuid.uuid4())})
    assert resp.status_code == 404


def test_reconstruct_accepts_uploaded_id(uploaded_id):
    resp = client.post("/api/reconstruct", data={"file_id": uploaded_id})
    assert resp.status_code == 200
