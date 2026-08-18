"""
Reuse real evidence images already stored in MinIO from manual testing sessions.

Do NOT generate new AI images — this module only downloads existing objects.
"""
from __future__ import annotations

import io

from minio import Minio

# Verified real images from MinIO (Aug 16–17 testing). Skip 284 B corrupt placeholders.
KNOWN_DEMO_OBJECTS: list[str] = [
    # CHANGELOG verified pipeline run (pHash a3ce68a98792f0dc, quality 100)
    "evidence/362c2044-176a-4e8f-98b0-8fdfd2fb1fa6/a940b6ab52684c6fa111d122dbff133b.jpg",
    # 97 KiB crop photo
    "evidence/82610055-47e4-4a89-82cc-5b9dd71f8b55/2a820bcf46a74fd0a5673eeae32ab959.jpg",
    # Aug 17 session image (56 KiB)
    "evidence/a3155615-99f7-4adc-9017-c81d87e576db/b1d3a61af9784c8cb7c26da0a9ee930e.jpg",
]

MIN_SIZE_BYTES = 10_000  # ignore corrupt tiny uploads


def _minio_client(endpoint: str, access_key: str, secret_key: str) -> Minio:
    return Minio(endpoint, access_key=access_key, secret_key=secret_key, secure=False)


def fetch_object_bytes(
    object_name: str,
    *,
    endpoint: str,
    access_key: str,
    secret_key: str,
    bucket: str,
) -> bytes:
    """Download a single object from MinIO."""
    client = _minio_client(endpoint, access_key, secret_key)
    response = client.get_object(bucket, object_name)
    try:
        return response.read()
    finally:
        response.close()
        response.release_conn()


def list_usable_demo_objects(
    *,
    endpoint: str,
    access_key: str,
    secret_key: str,
    bucket: str,
    max_count: int = 3,
) -> list[str]:
    """
    Return up to `max_count` real evidence object keys.
    Prefers KNOWN_DEMO_OBJECTS; falls back to bucket listing (size-filtered).
    """
    client = _minio_client(endpoint, access_key, secret_key)
    found: list[str] = []

    for key in KNOWN_DEMO_OBJECTS:
        try:
            stat = client.stat_object(bucket, key)
            if stat.size >= MIN_SIZE_BYTES:
                found.append(key)
        except Exception:
            continue
        if len(found) >= max_count:
            return found

    for obj in client.list_objects(bucket, prefix="evidence/", recursive=True):
        if obj.object_name and obj.size and obj.size >= MIN_SIZE_BYTES:
            if obj.object_name not in found:
                found.append(obj.object_name)
        if len(found) >= max_count:
            break

    return found


def load_demo_images(
    *,
    endpoint: str,
    access_key: str,
    secret_key: str,
    bucket: str,
    max_count: int = 3,
) -> list[tuple[str, bytes]]:
    """Return (object_key, bytes) pairs for reuse in tests and seed scripts."""
    keys = list_usable_demo_objects(
        endpoint=endpoint,
        access_key=access_key,
        secret_key=secret_key,
        bucket=bucket,
        max_count=max_count,
    )
    result: list[tuple[str, bytes]] = []
    for key in keys:
        data = fetch_object_bytes(
            key,
            endpoint=endpoint,
            access_key=access_key,
            secret_key=secret_key,
            bucket=bucket,
        )
        if len(data) >= MIN_SIZE_BYTES:
            result.append((key, data))
    return result
