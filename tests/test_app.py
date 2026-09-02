import asyncio
from pathlib import Path

import httpx

from backend.app.main import app

ROOT = Path(__file__).resolve().parents[1]


def request(method: str, path: str, **kwargs) -> httpx.Response:
    async def run() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.request(method, path, **kwargs)
    return asyncio.run(run())


def test_healthcheck():
    response = request("GET", "/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_sample_creates_logistics_dashboard():
    response = request("POST", "/api/datasets/sample")
    assert response.status_code == 200
    payload = response.json()
    assert payload["dataset"]["mode"] == "logistics"
    assert payload["dataset"]["total_rows"] == 7920
    assert {metric["id"] for metric in payload["metrics"]} >= {"records", "on-time", "cost"}
    assert {chart["id"] for chart in payload["charts"]} >= {"status", "monthly"}


def test_upload_rejects_non_excel():
    response = request(
        "POST",
        "/api/datasets",
        files={"file": ("dados.txt", b"nao e excel", "text/plain")},
    )
    assert response.status_code == 422


def test_analysis_filters_sample():
    created = request("POST", "/api/datasets/sample").json()
    dataset_id = created["dataset"]["id"]
    response = request(
        "POST",
        f"/api/datasets/{dataset_id}/analysis",
        json={"selections": {"regiao": ["Norte"]}, "page": 1, "page_size": 25},
    )
    assert response.status_code == 200
    payload = response.json()
    assert 0 < payload["visible_rows"] < created["visible_rows"]
    assert all(row["regiao"] == "Norte" for row in payload["table"]["rows"])
