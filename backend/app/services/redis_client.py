"""
Shared async Redis client for FastAPI-side usage (rate limiting / attempt
tracking). Separate from whatever connection app/workers/consumer.py uses
for Redis Streams — this one is a plain key-value client.
"""
from __future__ import annotations

from redis.asyncio import Redis

from app.config import settings

_redis_client: Redis | None = None


def get_redis_client() -> Redis:
    """Lazily create and cache a single connection pool for the app's lifetime."""
    global _redis_client
    if _redis_client is None:
        _redis_client = Redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


async def get_redis() -> Redis:
    """FastAPI dependency wrapper around get_redis_client()."""
    return get_redis_client()
