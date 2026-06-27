import pytest


@pytest.mark.asyncio
async def test_list_categories(auth_client):
    resp = await auth_client.get("/api/interview/categories")
    assert resp.status_code == 200
    assert len(resp.json()["categories"]) == 12


@pytest.mark.asyncio
async def test_create_session(auth_client):
    resp = await auth_client.post("/api/interview/sessions", json={"category": "Java基础"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["category"] == "Java基础"
    assert data["status"] == "in_progress"


@pytest.mark.asyncio
async def test_list_sessions(auth_client):
    await auth_client.post("/api/interview/sessions", json={"category": "JVM"})
    resp = await auth_client.get("/api/interview/sessions")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1
