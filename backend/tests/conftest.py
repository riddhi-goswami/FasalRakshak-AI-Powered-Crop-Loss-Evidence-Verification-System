"""
Shared pytest fixtures for FasalRakshak backend tests.

Integration tests require the docker-compose stack (Postgres, Redis, MinIO).
"""
from __future__ import annotations

import asyncio
import os
import socket
from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient

# Ensure settings resolve before app import (pytest collection runs from backend/)
os.environ.setdefault("APP_SECRET_KEY", "fasalrakshak_test_secret")
os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+asyncpg://fasalrakshak:fasalrakshak_secret@localhost:5432/fasalrakshak",
)
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("MINIO_ENDPOINT", "localhost:9000")
os.environ.setdefault("MINIO_ACCESS_KEY", "fasalrakshak_minio")
os.environ.setdefault("MINIO_SECRET_KEY", "fasalrakshak_minio_secret")
os.environ.setdefault("MINIO_BUCKET_NAME", "fasalrakshak-evidence")


def _port_open(host: str, port: int, timeout: float = 2.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def services_available() -> bool:
    """True when Postgres, Redis, and MinIO are reachable."""
    return (
        _port_open("localhost", 5432)
        and _port_open("localhost", 6379)
        and _port_open("localhost", 9000)
    )


@pytest.fixture(scope="session")
def require_services():
    """Skip integration tests when docker-compose stack is not running."""
    if not services_available():
        pytest.skip(
            "Integration stack unavailable. Start with: cd backend && docker compose up -d"
        )


@pytest.fixture(scope="session")
async def client(require_services) -> AsyncGenerator[AsyncClient, None]:
    """
    Async HTTP client wired to the FastAPI app with lifespan enabled.
    Starts the Redis Stream consumer as part of app startup.
    """
    from app.main import app

    async with app.router.lifespan_context(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
            # Allow consumer group to initialise
            await asyncio.sleep(1)
            yield ac


@pytest.fixture
async def db_session(require_services):
    """Yield a standalone async DB session for direct assertions."""
    from app.db.session import AsyncSessionLocal

    async with AsyncSessionLocal() as session:
        yield session
