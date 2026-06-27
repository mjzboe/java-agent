import asyncio
import uuid
import sqlite3
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy import String, JSON, event
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

sqlite3.register_adapter(uuid.UUID, str)

from backend.app.models import Base
from backend.app.database import get_db
from backend.app.main import app

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

engine = create_async_engine(TEST_DATABASE_URL, echo=False)
test_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@event.listens_for(engine.sync_engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB

    type_map = {
        PG_UUID: lambda: String(36),
        JSONB: lambda: JSON(),
    }
    for table in Base.metadata.sorted_tables:
        for column in table.columns:
            for pg_type, replacement_factory in type_map.items():
                if isinstance(column.type, pg_type):
                    column.type = replacement_factory()

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def override_get_db():
    async with test_session() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def auth_client(client: AsyncClient):
    reg_resp = await client.post("/api/auth/register", json={
        "username": "testuser",
        "password": "testpass123",
    })
    token = reg_resp.json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client
