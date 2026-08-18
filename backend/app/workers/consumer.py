"""
Redis Stream Consumer — per ARCHITECTURE.md Decision 5-A.
Runs as a long-lived background task launched from FastAPI lifespan.

Event format published to the stream:
  {
    "loss_report_id": "<uuid>",
    "object_name": "<minio-object-key>",
    "lat": "<float>",
    "lon": "<float>",
  }
"""
from __future__ import annotations

import asyncio
import logging
import uuid

import redis.asyncio as aioredis

from app.config import settings
from app.db.session import AsyncSessionLocal
from app.models.loss_report import LossReport
from app.workers.ai_pipeline import run_ai_pipeline

logger = logging.getLogger(__name__)

BLOCK_MS = 5_000   # Block on XREADGROUP for up to 5 seconds before looping
MAX_RETRIES = 3


async def _ensure_consumer_group(redis: aioredis.Redis) -> None:
    """Create stream and consumer group if they don't already exist."""
    try:
        await redis.xgroup_create(
            settings.redis_stream_name,
            settings.redis_consumer_group,
            id="0",
            mkstream=True,
        )
    except aioredis.ResponseError as exc:
        if "BUSYGROUP" not in str(exc):
            raise


async def _process_message(redis: aioredis.Redis, msg_id: bytes, fields: dict) -> None:
    loss_report_id = uuid.UUID(fields[b"loss_report_id"].decode())
    object_name = fields[b"object_name"].decode()
    lat = float(fields[b"lat"].decode())
    lon = float(fields[b"lon"].decode())

    async with AsyncSessionLocal() as db:
        report = await db.get(LossReport, loss_report_id)
        if report is None:
            logger.error("LossReport %s not found; skipping.", loss_report_id)
            return
        await run_ai_pipeline(db, report, object_name, lat, lon)

    await redis.xack(settings.redis_stream_name, settings.redis_consumer_group, msg_id)
    logger.info("Processed and ACKed event %s for report %s", msg_id, loss_report_id)


async def run_consumer(consumer_name: str = "worker-1") -> None:
    """
    Long-running Redis Stream consumer.
    Launched as a background task by the FastAPI lifespan.
    """
    redis: aioredis.Redis = aioredis.from_url(
        settings.redis_url, 
        decode_responses=False,
        socket_timeout=None
    )
    await _ensure_consumer_group(redis)

    logger.info("Redis Stream consumer '%s' started on stream '%s'",
                consumer_name, settings.redis_stream_name)

    while True:
        try:
            messages = await redis.xreadgroup(
                groupname=settings.redis_consumer_group,
                consumername=consumer_name,
                streams={settings.redis_stream_name: ">"},
                count=5,
                block=BLOCK_MS,
            )
            if not messages:
                continue

            for _stream, msg_list in messages:
                for msg_id, fields in msg_list:
                    try:
                        await _process_message(redis, msg_id, fields)
                    except Exception:
                        logger.exception("Failed to process message %s", msg_id)

        except asyncio.CancelledError:
            logger.info("Consumer '%s' shutting down.", consumer_name)
            break
        except Exception:
            logger.exception("Consumer error — retrying in 3 s.")
            await asyncio.sleep(3)

    await redis.aclose()


async def publish_ai_event(
    redis_url: str,
    loss_report_id: str,
    object_name: str,
    lat: float,
    lon: float,
) -> None:
    """Publishes a loss_report_created event to the Redis Stream."""
    redis: aioredis.Redis = aioredis.from_url(redis_url, decode_responses=False)
    await redis.xadd(
        settings.redis_stream_name,
        {
            "loss_report_id": loss_report_id,
            "object_name": object_name,
            "lat": str(lat),
            "lon": str(lon),
        },
    )
    await redis.aclose()
