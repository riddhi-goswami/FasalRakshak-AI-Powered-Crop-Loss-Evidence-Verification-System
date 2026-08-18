#!/usr/bin/env bash
# Phase 5.3.6 — manual verification against a LIVE server.
# Run your backend first (uvicorn app.main:app --reload), then:
#   chmod +x tests/manual_test_login_lockout.sh
#   ./tests/manual_test_login_lockout.sh
#
# Uses a phone number that does NOT exist, so every attempt fails on purpose.

BASE_URL="${BASE_URL:-http://localhost:8000}"
PHONE="9999999999"
WRONG_PASS="wrongpass123"

echo "== 5.3.6 manual test: login lockout against $BASE_URL =="
echo

echo "-- Firing 5 failed attempts (should all return 401) --"
for i in $(seq 1 5); do
  code=$(curl -s -o /tmp/resp.json -w "%{http_code}" -X POST "$BASE_URL/api/auth/login" \
    -H "Content-Type: application/json" \
    -d "{\"phone\": \"$PHONE\", \"password\": \"$WRONG_PASS\"}")
  echo "Attempt $i -> HTTP $code : $(cat /tmp/resp.json)"
done

echo
echo "-- 6th attempt (should now return 429, locked) --"
code=$(curl -s -o /tmp/resp.json -w "%{http_code}" -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"phone\": \"$PHONE\", \"password\": \"$WRONG_PASS\"}" -D /tmp/headers.txt)
echo "HTTP $code : $(cat /tmp/resp.json)"
echo "Retry-After header: $(grep -i retry-after /tmp/headers.txt)"

if [ "$code" = "429" ]; then
  echo "PASS: locked out after 5 failures."
else
  echo "FAIL: expected 429, got $code"
fi

echo
echo "-- Confirming a DIFFERENT phone number is unaffected (should be 401, not 429) --"
code=$(curl -s -o /tmp/resp.json -w "%{http_code}" -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"phone\": \"8888888888\", \"password\": \"$WRONG_PASS\"}")
echo "HTTP $code : $(cat /tmp/resp.json)"
if [ "$code" = "401" ]; then
  echo "PASS: unrelated phone number not locked out."
else
  echo "FAIL: expected 401, got $code — identifiers may not be isolated correctly."
fi

echo
echo "-- To verify unlock: wait for login_lockout_seconds (default 900s / 15min), then retry --"
echo "   Or temporarily set LOGIN_LOCKOUT_SECONDS=5 in .env to test faster."
