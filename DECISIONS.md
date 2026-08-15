# ARCHITECTURE & PRODUCT DECISIONS LOG

## Decision 001: Front-end Deployment Architecture
* **Date**: 2026-08-15
* **Status**: Accepted
* **Context**: Technical Blueprint specified dual clients (Kotlin Android App + Next.js Dashboard).
* **Decision**: Adopt a **Unified Web Application Architecture** (Next.js 14 Responsive PWA for farmers + Desktop Dashboard for officials).
* **Reasoning**: HTML5 MediaDevices camera API + Geolocation API provide native image geotagging directly inside mobile web browsers. PWA Service Workers handle offline queueing, eliminating dual-codebase maintenance for SIH 2026.

---

## Decision 002: Perceptual Hashing & Duplicate Detection
* **Date**: 2026-08-15
* **Status**: Accepted
* **Context**: Need to detect reused or resubmitted photos across different claims without heavy model overhead.
* **Decision**: Use 64-bit `pHash` (DCT perceptual hashing) with Hamming distance comparison indexed via PostgreSQL `pgvector`.
* **Reasoning**: Near instantaneous lookup with zero GPU requirements for duplicate image fraud audits.

---

## Decision 003: Historical Weather API Integration
* **Date**: 2026-08-15
* **Status**: Accepted
* **Context**: Verifying loss claims against weather disaster events.
* **Decision**: Use Open-Meteo Historical Archive API as primary meteorological data source.
* **Reasoning**: High precision, free tier for SIH 2026, global coverage, and simple JSON responses for rainfall, temperature, and wind speed.
