from __future__ import annotations

from pathlib import Path

import h5py
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import create_app


@pytest.fixture()
def api_client(tmp_path, monkeypatch) -> TestClient:
    template_file = tmp_path / "templates.json"
    monkeypatch.setenv("TEMPLATE_FILE", str(template_file))
    get_settings.cache_clear()
    app = create_app()
    return TestClient(app)


@pytest.fixture()
def sample_hdf5(tmp_path) -> Path:
    file_path = tmp_path / "sample.h5"
    with h5py.File(file_path, "w") as handle:
        entry = handle.create_group("entry")
        entry.create_dataset("vector", data=np.arange(10))
        entry.create_dataset("matrix", data=np.arange(16).reshape(4, 4))
        cube = handle.create_dataset("cube", data=np.arange(3 * 4 * 4).reshape(3, 4, 4))
        cube.attrs["description"] = "demo"
    return file_path


def test_template_crud(api_client: TestClient):
    response = api_client.get("/api/templates")
    assert response.status_code == 200
    assert response.json() == {"paths": []}

    response = api_client.post("/api/templates", json={"path": "/tmp/file.h5"})
    assert response.status_code == 201
    assert response.json()["paths"] == ["/tmp/file.h5"]

    response = api_client.delete("/api/templates", json={"path": "/tmp/file.h5"})
    assert response.status_code == 200
    assert response.json()["paths"] == []


def test_hdf_tree_generation(api_client: TestClient, sample_hdf5: Path):
    response = api_client.post("/api/hdf/tree", json={"file_path": str(sample_hdf5)})
    assert response.status_code == 200
    payload = response.json()
    assert any(node["key"].startswith("/entry") for node in payload)


def test_dataset_metadata(api_client: TestClient, sample_hdf5: Path):
    response = api_client.post(
        "/api/hdf/dataset/metadata",
        json={"file_path": str(sample_hdf5), "dataset_path": "/entry/vector"},
    )
    assert response.status_code == 200
    meta = response.json()
    assert meta["ndim"] == 1
    assert meta["shape"] == [10]


def test_dataset_values(api_client: TestClient, sample_hdf5: Path):
    response = api_client.post(
        "/api/hdf/dataset/data",
        json={"file_path": str(sample_hdf5), "dataset_path": "/entry/matrix"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["ndim"] == 2
    assert len(data["values"]) == 4


def test_dataset_slice(api_client: TestClient, sample_hdf5: Path):
    response = api_client.post(
        "/api/hdf/dataset/data",
        json={
            "file_path": str(sample_hdf5),
            "dataset_path": "/cube",
            "slice_index": 1,
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["slice_index"] == 1
    assert payload["original_ndim"] == 3


def test_csv_download(api_client: TestClient, sample_hdf5: Path):
    response = api_client.post(
        "/api/hdf/dataset/csv",
        json={"file_path": str(sample_hdf5), "dataset_path": "/entry/vector"},
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "entry_vector" in response.headers["content-disposition"]


def test_invalid_dataset(api_client: TestClient, sample_hdf5: Path):
    response = api_client.post(
        "/api/hdf/dataset/data",
        json={"file_path": str(sample_hdf5), "dataset_path": "/entry"},
    )
    assert response.status_code == 404
