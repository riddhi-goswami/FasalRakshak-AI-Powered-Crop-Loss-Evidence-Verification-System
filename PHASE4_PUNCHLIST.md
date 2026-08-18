# Phase 4 — SIH Demo Punch List

Generated from end-to-end integration testing, seed script run, and API verification (2026-08-17).

---

## What is complete

| Task | Status | Artifact |
|------|--------|----------|
| E2E integration test (submit → AI → official verify) | Done | `backend/tests/integration/test_e2e_report_workflow.py` |
| Demo seed data (15 reports, 9 farms, 3 states) | Done | `backend/scripts/seed_demo_data.py` |
| Reused MinIO images (3 real photos, no AI generation) | Done | `backend/tests/helpers/demo_images.py` |
| Duplicate pHash fraud demo | Done | Doraha duplicate report (`6b218f8b...`) |
| Weather-correlated flood demo | Done | Ludhiana Doraha, 2025-07-15 (Open-Meteo archive) |
| GIS map clusters | Done | 8 village clusters across Punjab / Maharashtra / Karnataka |

### Run commands

```bash
# 1. Infrastructure
cd backend && docker compose up -d

# 2. API server
uvicorn app.main:app --reload --port 8000

# 3. Seed demo data (once)
python scripts/seed_demo_data.py

# 4. Integration tests
python -m pytest tests/integration/ -v -m integration

# 5. Verify seed output
python scripts/verify_demo_data.py
```

### Demo logins (password: `demo123`)

- **Official:** `sih_official_demo`
- **Farmers:** `sih_farmer_p01`, `sih_farmer_p02`, `sih_farmer_m01`, `sih_farmer_k01`, `sih_farmer_k02`

---

## CV model coverage (explicit — do not misrepresent in pitch)

MobileNetV3-Small has **9 trained classes** only:

| Crop | Classes |
|------|---------|
| Wheat | Healthy, Submerged, Lodged |
| Rice | Healthy, Inundated, Blight |
| Cotton | Healthy, Defoliated, Boll Rot |

| Incident type | CV covered? | How seeded reports are scored |
|---------------|-------------|-------------------------------|
| Flood | Yes | Full V term from CV; weather W weighted normally |
| Pest Outbreak | Partial | CV runs; nearest class may match Rice_Blight / Cotton_Boll_Rot |
| Drought | **No** | `cv_mismatch_warning` flag; V is unreliable pixel match |
| Hail | **No** | `cv_mismatch_warning` flag |
| Fire | **No** | `cv_mismatch_warning` flag |
| Frost | **No** | `cv_mismatch_warning` flag |
| Cyclone | **No** | `cv_mismatch_warning` flag |
| Landslide | **No** | `cv_mismatch_warning` flag |

For uncovered types, tell judges: *"CV still runs on pixels but flags mismatch — officials weight weather correlation (W) and quality (Q) more heavily."*

---

## Bugs / rough edges (flagged — not silently patched)

### P0 — Status vocabulary mismatch (AI vs dashboard)

**Symptom:** AI pipeline sets `auto_approved`, `auto_rejected`, `under_review`. Official PATCH endpoint and dashboard UI only know `verified`, `rejected`, `under_review`, `more_info_required`.

**Impact:** Dashboard status badges may show unstyled/unknown state for `auto_*` reports. Farmer claims page only styles `verified` / `rejected`.

**Where:** `ai_pipeline.py` (verdict), `reports.py` VALID_STATUSES, `dashboard/page.tsx`, `farmer/claims/page.tsx`

**Fix needed:** Map `auto_approved` → display as "AI Approved (pending official)" or normalize to `under_review` on write; add badge styles for auto statuses.

---

### P1 — `users.phone` VARCHAR(20) too short

**Symptom:** Descriptive demo phones like `e2e_official_a9d79977` (21 chars) fail registration.

**Impact:** Integration tests and seed script must use abbreviated phones (`sih_farmer_p01`).

**Fix needed:** Widen column to VARCHAR(30) or document 20-char limit.

---

### P1 — Missing declared dependencies in `pyproject.toml`

**Symptom:** Fresh install misses `shapely` and `pgvector` (required at import time).

**Impact:** Tests and server fail on clean venv until manually installed.

**Fix needed:** Add `shapely>=2.0` and `pgvector>=0.2` to dependencies.

---

### P2 — Pytest + asyncpg event loop warning on multi-test runs

**Symptom:** Second integration test can error with `Event loop is closed` when fixtures tear down aggressively.

**Mitigation applied:** Session-scoped client fixture + `asyncio_default_fixture_loop_scope = "session"`.

**Note:** Do not run pytest while uvicorn occupies the same app lifespan on port 8000 — use one or the other.

---

### P2 — Dashboard hardcoded demo official auto-login

**Symptom:** Dashboard always tries `demo_official_001` / registers if missing, ignoring `sih_official_demo` seed user.

**Impact:** SIH demo should use seeded official account or dashboard will show a different user's session.

**Workaround for pitch:** Log in manually as `sih_official_demo` before opening dashboard, or update dashboard constant.

---

### P2 — Pending (submitted) report has no evidence in DB

**Symptom:** Athani pending report (`skip_ai=True`) has MinIO upload but no `evidence` row — dashboard shows no image / empty AI drawer.

**Impact:** "Submitted" status demo works in list, but evidence drawer is empty until AI runs.

**Fix needed:** Seed script should insert minimal `evidence` row for pending reports, or run partial pipeline.

---

### P3 — Windows console encoding in seed script

**Symptom:** Unicode arrows/checkmarks crash on cp1252 terminals.

**Fix applied:** ASCII-only log output in seed script.

---

## Pitch walkthrough script (5 min)

1. **Farmer PWA** (`/farmer`) — log in as `sih_farmer_p01`, show flood submission wizard (or point to existing Doraha claims).
2. **AI processing** — open official inbox; show Doraha cluster with confidence scores, quality, weather correlation populated (no manual DB edits).
3. **Fraud demo** — select duplicate Doraha report; show `image_duplicate` critical flag and low/zero integrity score.
4. **CV mismatch demo** — open Hail or Drought report; show `cv_mismatch_warning` in anomaly flags.
5. **Weather demo** — Doraha Flood cluster on GIS map; click cluster card showing rainfall narrative from Open-Meteo.
6. **Official action** — verify or reject an `under_review` report; confirm audit remarks in case history (DB or future UI).
7. **Status variety** — inbox shows mix of `under_review`, `verified`, `rejected`, `auto_rejected`, `submitted` (Athani pending).

---

## ROADMAP Phase 4 checklist

- [x] End-to-end integration test
- [x] Realistic sample data seed script
- [x] Pitch walkthrough dry run documented (this file)
