"""
Phase 5.3.6 — unit tests for app/services/rate_limiter.py.

Uses fakeredis so these run with no real Redis / DB / server needed:
    pip install fakeredis --break-system-packages
    pytest tests/test_rate_limiter.py -v
"""
import asyncio

import pytest
from fakeredis.aioredis import FakeRedis

from app.services.rate_limiter import RateLimiter


@pytest.fixture
async def redis():
    r = FakeRedis()
    yield r
    await r.flushall()


@pytest.mark.asyncio
async def test_hit_allows_under_limit(redis):
    limiter = RateLimiter(redis)
    for _ in range(4):
        result = await limiter.hit("test", "ip1", limit=5, window_seconds=60)
        assert result.allowed
    assert await limiter.get_count("test", "ip1") == 4


@pytest.mark.asyncio
async def test_hit_blocks_over_limit(redis):
    limiter = RateLimiter(redis)
    for _ in range(5):
        result = await limiter.hit("test", "ip1", limit=5, window_seconds=60)
    assert result.allowed  # exactly at limit — still allowed
    result = await limiter.hit("test", "ip1", limit=5, window_seconds=60)
    assert not result.allowed  # 6th hit — over limit
    assert result.current_count == 6


@pytest.mark.asyncio
async def test_reset_clears_counter(redis):
    limiter = RateLimiter(redis)
    for _ in range(5):
        await limiter.hit("test", "ip1", limit=5, window_seconds=60)
    await limiter.reset("test", "ip1")
    assert await limiter.get_count("test", "ip1") == 0


@pytest.mark.asyncio
async def test_window_expires(redis):
    limiter = RateLimiter(redis)
    await limiter.hit("test", "ip1", limit=5, window_seconds=1)
    assert await limiter.get_count("test", "ip1") == 1
    await asyncio.sleep(1.2)
    assert await limiter.get_count("test", "ip1") == 0  # expired, key gone


@pytest.mark.asyncio
async def test_different_identifiers_dont_interfere(redis):
    limiter = RateLimiter(redis)
    for _ in range(5):
        await limiter.hit("test", "ip1", limit=5, window_seconds=60)
    result = await limiter.hit("test", "ip2", limit=5, window_seconds=60)
    assert result.allowed  # ip2 untouched by ip1's attempts
    assert result.current_count == 1


@pytest.mark.asyncio
async def test_lock_and_is_locked(redis):
    limiter = RateLimiter(redis)
    locked, retry_after = await limiter.is_locked("login_fail", "1.2.3.4:9999999999")
    assert not locked

    await limiter.lock("login_fail", "1.2.3.4:9999999999", lock_seconds=5)
    locked, retry_after = await limiter.is_locked("login_fail", "1.2.3.4:9999999999")
    assert locked
    assert 0 < retry_after <= 5


@pytest.mark.asyncio
async def test_lock_expires(redis):
    limiter = RateLimiter(redis)
    await limiter.lock("login_fail", "ip1", lock_seconds=1)
    locked, _ = await limiter.is_locked("login_fail", "ip1")
    assert locked
    await asyncio.sleep(1.2)
    locked, _ = await limiter.is_locked("login_fail", "ip1")
    assert not locked


@pytest.mark.asyncio
async def test_scopes_are_isolated(redis):
    """login_fail attempts shouldn't affect a 'register' scope for the same identifier."""
    limiter = RateLimiter(redis)
    for _ in range(5):
        await limiter.hit("login_fail", "ip1", limit=5, window_seconds=60)
    result = await limiter.hit("register", "ip1", limit=5, window_seconds=60)
    assert result.allowed
    assert result.current_count == 1
