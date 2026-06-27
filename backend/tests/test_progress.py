import pytest


@pytest.mark.asyncio
async def test_get_all_progress(auth_client):
    resp = await auth_client.get("/api/progress")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 12


@pytest.mark.asyncio
async def test_get_dashboard(auth_client):
    resp = await auth_client.get("/api/progress/dashboard/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert "categories" in data
    assert "total_pending_reviews" in data
    assert "overall_accuracy" in data
