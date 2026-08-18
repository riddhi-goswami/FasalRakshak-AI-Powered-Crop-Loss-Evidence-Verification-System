"""
Generic Redis-backed rate limiter / attempt counter.

Used for:
- Login brute-force lockout (per IP+identifier)
- Endpoint-level throttling (per IP)

Algorithm: fixed-window counter with TTL (simple, low-overhead, sufficient
for auth endpoints). Not a true sliding window — acceptable tradeoff here.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from redis.asyncio import Redis


@dataclass
class RateLimitResult:
    allowed: bool
    current_count: int
    limit: int
    retry_after: int  # seconds until window resets / lock expires


class RateLimiter:
    """
    Fixed-window counter backed by Redis.

    Key format: rl:{scope}:{identifier}
    """

    def __init__(self, redis: Redis, key_prefix: str = "rl"):
        self.redis = redis
        self.key_prefix = key_prefix

    def _key(self, scope: str, identifier: str) -> str:
        return f"{self.key_prefix}:{scope}:{identifier}"

    async def hit(self, scope: str, identifier: str, limit: int, window_seconds: int) -> RateLimitResult:
        """
        Register one attempt/request. Returns whether it's within limit.
        Uses INCR + EXPIRE (set only on first hit) for atomicity via pipeline.
        """
        key = self._key(scope, identifier)

        pipe = self.redis.pipeline()
        pipe.incr(key)
        pipe.ttl(key)
        count, ttl = await pipe.execute()

        if ttl == -1:  # key just created, no TTL set yet
            await self.redis.expire(key, window_seconds)
            ttl = window_seconds

        allowed = count <= limit
        return RateLimitResult(
            allowed=allowed,
            current_count=count,
            limit=limit,
            retry_after=max(ttl, 0),
        )

    async def get_count(self, scope: str, identifier: str) -> int:
        key = self._key(scope, identifier)
        val = await self.redis.get(key)
        return int(val) if val else 0

    async def reset(self, scope: str, identifier: str) -> None:
        """Clear counter (call on successful login)."""
        await self.redis.delete(self._key(scope, identifier))

    async def lock(self, scope: str, identifier: str, lock_seconds: int) -> None:
        """Explicitly set a hard lock, independent of the counter window."""
        key = self._key(f"{scope}:lock", identifier)
        await self.redis.set(key, "1", ex=lock_seconds)

    async def is_locked(self, scope: str, identifier: str) -> tuple[bool, int]:
        key = self._key(f"{scope}:lock", identifier)
        ttl = await self.redis.ttl(key)
        return (ttl > 0, max(ttl, 0))
