"""
Phase 5.4.6 — unit tests for the magic-byte verification logic used in
app/api/reports.py's submit_loss_report (5.4.3 fix).

Tests the actual PIL.Image.open().verify() behavior in isolation — no
FastAPI app, DB, or MinIO needed. Run:
    pytest tests/test_upload_validation.py -v
"""
import io

import pytest
from PIL import Image, UnidentifiedImageError


def _make_real_jpeg_bytes() -> bytes:
    img = Image.new("RGB", (10, 10), color=(255, 0, 0))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def _check_is_real_image(data: bytes) -> bool:
    """Mirrors the exact check added to reports.py."""
    try:
        probe = Image.open(io.BytesIO(data))
        probe.verify()
        return True
    except (UnidentifiedImageError, OSError):
        return False


def test_real_jpeg_passes():
    assert _check_is_real_image(_make_real_jpeg_bytes())


def test_real_png_passes():
    img = Image.new("RGB", (10, 10), color=(0, 255, 0))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    assert _check_is_real_image(buf.getvalue())


def test_plain_text_labeled_as_image_fails():
    """Simulates a spoofed upload: plain text bytes with a fake image/jpeg content-type."""
    fake = b"this is definitely not an image, just plain text pretending to be one"
    assert not _check_is_real_image(fake)


def test_empty_bytes_fail():
    assert not _check_is_real_image(b"")


def test_truncated_jpeg_header_only_fails():
    """Just the JPEG magic bytes with no actual image data — should not verify."""
    fake = b"\xff\xd8\xff\xe0" + b"\x00" * 10
    assert not _check_is_real_image(fake)


def test_html_payload_fails():
    fake = b"<html><body><script>alert(1)</script></body></html>"
    assert not _check_is_real_image(fake)
