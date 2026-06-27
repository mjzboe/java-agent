import pytest


@pytest.mark.asyncio
async def test_get_stats_empty(auth_client):
    resp = await auth_client.get("/api/wrong-questions/stats")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0
    assert data["pending"] == 0


@pytest.mark.asyncio
async def test_list_wrong_questions_empty(auth_client):
    resp = await auth_client.get("/api/wrong-questions")
    assert resp.status_code == 200
    assert resp.json() == []
