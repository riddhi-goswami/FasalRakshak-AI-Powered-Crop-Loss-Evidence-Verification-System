# CHANGELOG: FasalRakshak

## [1.0.0-foundation] - 2026-08-15

### Added
- Created complete pre-coding documentation foundation:
  - [`README.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/README.md)
  - [`PROJECT_VISION.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/PROJECT_VISION.md)
  - [`REQUIREMENTS.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/REQUIREMENTS.md)
  - [`ARCHITECTURE.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/ARCHITECTURE.md)
  - [`DATABASE_DESIGN.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/DATABASE_DESIGN.md)
  - [`API_SPECIFICATION.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/API_SPECIFICATION.md)
  - [`UI_UX_SPECIFICATION.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/UI_UX_SPECIFICATION.md)
  - [`ML_SPECIFICATION.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/ML_SPECIFICATION.md)
  - [`CONSTRAINTS.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/CONSTRAINTS.md)
  - [`AI_INSTRUCTIONS.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/AI_INSTRUCTIONS.md)
  - [`ROADMAP.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/ROADMAP.md)
  - [`TASKS.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/TASKS.md)
  - [`DECISIONS.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/DECISIONS.md)
  - [`TESTING.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/TESTING.md)
  - [`SECURITY.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/SECURITY.md)
  - [`ERROR_HANDLING.md`](file:///C:/Users/Lenovo/Programming/Projects/FasalRakshak-AI-Powered-Crop-Loss-Evidence-Verification-System/ERROR_HANDLING.md)
---

## [1.0.1-bugfix] - 2026-08-16

### Fixed

- **Redis Stream Consumer — socket_timeout mismatch** (ackend/app/workers/consumer.py)
  - The xreadgroup call was configured with lock=5000 (5 s) but the ioredis client had no
    explicit socket_timeout, causing the Python client to raise
    
edis.exceptions.TimeoutError: Timeout reading from localhost:6379 every ~3 s in an infinite
    retry loop before Redis could respond.
  - **Fix:** Added socket_timeout=None to the dedicated ioredis.from_url(...) instantiation
    inside 
un_consumer(). This client is local to the consumer and not shared with non-blocking
    callers, so global timeout behaviour is unchanged.

- **pgvector duplicate-search query — operator type mismatch** (ackend/app/services/cv_service.py)
  - After the Redis fix, the AI pipeline crashed on the perceptual-hash duplicate lookup with:
    operator does not exist: vector <-> character varying
    because syncpg inferred the :vec bind parameter as VARCHAR.
  - **Fix:** Replaced :vec::vector (which confused SQLAlchemy text() parser, causing KeyError: vec)
    with standard SQL CAST(:vec AS vector) so both SQLAlchemy and asyncpg resolve the type correctly.

### Verified (runtime logs — 2026-08-16 12:18 IST)

Full AI pipeline executed end-to-end for report 362c2044-176a-4e8f-98b0-8fdfd2fb1fa6:

| Step | Result |
|---|---|
| Redis consumer idle (no TimeoutError) | ✅ |
| pgvector duplicate search | ✅ No duplicate found |
| Open-Meteo weather fetch | ✅ 12.8 mm rain, 30.4 °C, 7.3 km/h wind |
| Confidence score written | ✅ 63.22 |
| AI assessment inserted | ✅ Wheat_Healthy / No Visible Damage (24.13% confidence) |
| Evidence record inserted | ✅ pHash a3ce68a98792f0dc, quality score 100.0 |
| Weather event inserted | ✅ Normal / Mild, anomaly score 59.1 |
| Report status updated | ✅ under_review |
| Redis stream message ACKed | ✅ |
