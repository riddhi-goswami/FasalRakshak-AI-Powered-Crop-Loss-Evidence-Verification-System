#!/usr/bin/env bash
# Phase 5.4.6 — manual verification against a LIVE server.
# Requires a valid farmer JWT (login first, or paste one below).
#
# Usage:
#   FARMER_TOKEN="eyJ..." ./tests/manual_test_upload_hardening.sh
#
# BASE_URL defaults to localhost:8000.

BASE_URL="${BASE_URL:-http://localhost:8000}"
TOKEN="${FARMER_TOKEN:?Set FARMER_TOKEN to a valid farmer access token}"

TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

COMMON_FIELDS=(
  -F "crop_type=Wheat"
  -F "incident_type=Flood"
  -F "village=Testville"
  -F "district=Testdistrict"
  -F "state=Teststate"
  -F "lat=26.4499"
  -F "lng=80.3319"
  -F "incident_time=2026-08-01T10:00:00"
)

echo "== 5.4.6 manual test: upload hardening against $BASE_URL =="
echo

# ---------------------------------------------------------------------------
echo "-- Test 1: oversized file (11 MB, exceeds 10 MB cap) — expect 413 --"
head -c $((11 * 1024 * 1024)) /dev/urandom > "$TMP_DIR/big.jpg"
code=$(curl -s -o /tmp/resp.json -w "%{http_code}" -X POST "$BASE_URL/api/reports/submit" \
  -H "Authorization: Bearer $TOKEN" \
  "${COMMON_FIELDS[@]}" \
  -F "description=oversize file test" \
  -F "file=@$TMP_DIR/big.jpg;type=image/jpeg")
echo "HTTP $code : $(cat /tmp/resp.json)"
[ "$code" = "413" ] && echo "PASS" || echo "FAIL: expected 413, got $code"
echo

# ---------------------------------------------------------------------------
echo "-- Test 2: spoofed image (text file labeled image/jpeg) — expect 422 --"
echo "not an image, just text pretending to be one" > "$TMP_DIR/fake.jpg"
code=$(curl -s -o /tmp/resp.json -w "%{http_code}" -X POST "$BASE_URL/api/reports/submit" \
  -H "Authorization: Bearer $TOKEN" \
  "${COMMON_FIELDS[@]}" \
  -F "description=spoofed image test" \
  -F "file=@$TMP_DIR/fake.jpg;type=image/jpeg")
echo "HTTP $code : $(cat /tmp/resp.json)"
[ "$code" = "422" ] && echo "PASS" || echo "FAIL: expected 422, got $code"
echo

# ---------------------------------------------------------------------------
echo "-- Test 3: overlength description (2000 chars, cap is 1000) — expect 422 --"
python3 -c "import sys; sys.stdout.write('a' * 2000)" > "$TMP_DIR/long_desc.txt"
LONG_DESC=$(cat "$TMP_DIR/long_desc.txt")
# minimal valid JPEG so we isolate the description-length failure
python3 -c "
from PIL import Image
Image.new('RGB', (10, 10), color=(255, 0, 0)).save('$TMP_DIR/valid.jpg', format='JPEG')
"
code=$(curl -s -o /tmp/resp.json -w "%{http_code}" -X POST "$BASE_URL/api/reports/submit" \
  -H "Authorization: Bearer $TOKEN" \
  "${COMMON_FIELDS[@]}" \
  -F "description=$LONG_DESC" \
  -F "file=@$TMP_DIR/valid.jpg;type=image/jpeg")
echo "HTTP $code : $(cat /tmp/resp.json | head -c 200)..."
[ "$code" = "422" ] && echo "PASS" || echo "FAIL: expected 422, got $code"
echo

# ---------------------------------------------------------------------------
echo "-- Test 4: baseline valid submission — expect 201 --"
code=$(curl -s -o /tmp/resp.json -w "%{http_code}" -X POST "$BASE_URL/api/reports/submit" \
  -H "Authorization: Bearer $TOKEN" \
  "${COMMON_FIELDS[@]}" \
  -F "description=valid baseline test" \
  -F "file=@$TMP_DIR/valid.jpg;type=image/jpeg")
echo "HTTP $code : $(cat /tmp/resp.json)"
[ "$code" = "201" ] && echo "PASS: valid uploads still work." || echo "FAIL: expected 201, got $code"
