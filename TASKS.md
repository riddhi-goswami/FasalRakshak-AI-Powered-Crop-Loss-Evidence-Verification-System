# EXECUTABLE TASKS & BACKLOG: FasalRakshak

## Milestone 1: Foundation & Pre-Coding Documentation
- [x] Read and extract requirements from `IMP Doc` directory.
- [x] Create core documentation files (`README.md`, `PROJECT_VISION.md`, `REQUIREMENTS.md`, `ARCHITECTURE.md`, `DATABASE_DESIGN.md`, `CONSTRAINTS.md`, `AI_INSTRUCTIONS.md`, `ROADMAP.md`).
- [x] Create specialized specification files (`API_SPECIFICATION.md`, `UI_UX_SPECIFICATION.md`, `ML_SPECIFICATION.md`, `DECISIONS.md`, `TESTING.md`, `SECURITY.md`, `ERROR_HANDLING.md`).

---

## Milestone 2: AI Engine & Backend Core
- [x] Build Python FastAPI application structure.
- [x] Implement OpenCV Laplacian blur detection engine.
- [x] Implement Perceptual Image Hashing (`pHash`) for duplicate audit.
- [x] Implement Open-Meteo weather API correlation engine.
- [x] Implement composite AI confidence scoring engine.
- [x] Implement AI auto-judgment (auto_approved/auto_rejected) based on score thresholds.

---

## Milestone 3: Web Application Frontend
- [x] Initialize Next.js 14 Web Application with TypeScript & Tailwind CSS.
- [x] Build responsive dual interface (Official Verification Inbox + Farmer PWA Reporting Wizard).
- [x] Integrate frontend with backend API (`http://localhost:8000/api`).

---

## Phase 5: Secure Identity & Access Hardening
- [x] Rebuild auth system (database-backed, role-separated).
- [x] Implement admin-created/invite-gated flow for Official accounts.
- [x] Add Argon2/bcrypt password hashing.
- [x] Implement short-lived JWT access and refresh tokens, plus token revocation.
- [x] Add Redis-backed rate limiting to auth endpoints.
- [x] Perform input validation, SQL injection audit, and file upload hardening.
- [x] Restrict CORS and extend audit logging for auth events.
- [x] **5.1 — Password & Token Foundations**
  - [x] Argon2/bcrypt password hashing on register/login.
  - [x] Short-lived access tokens (15-30 min) + refresh token issuance and refresh endpoint.
  - [x] JWT secret loaded from `.env`, never hardcoded.
  - [x] Done when: register → login → refresh token cycle works end-to-end, verified with real requests.
- [x] **5.2 — Role Separation & Admin-Gated Official Accounts**
  - [x] Public `/auth/register` locked to farmer role only.
  - [x] Admin-only endpoint or invite-code mechanism for creating official accounts.
  - [x] Server-side role checks as middleware/dependency on all official-only routes.
  - [x] Done when: public registration as "official" is rejected; an admin-created official account can log in and access official-only routes.
- [x] **5.3 — Brute-Force Protection & Token Revocation**
  - [x] Redis-backed rate limiting on `/auth/login` and `/auth/register`.
  - [x] Logout with token revocation (blocklist or equivalent).
  - [x] Done when: rapid repeated login attempts get rate-limited; a logged-out token is rejected on next use.
- [x] **5.4 — Input/Injection/Upload Hardening Audit**
  - [x] Audit every endpoint for Pydantic validation coverage.
  - [x] Confirm no raw SQL string interpolation anywhere.
  - [x] Confirm file upload validation (type/size/content).
  - [x] CORS restricted to explicit allowed origins.
  - [x] Done when: a full endpoint validation report is produced and any gap found is fixed and re-verified.
- [x] **5.5 — Auth Audit Logging**
  - [x] Extend `case_history` pattern (or add a parallel `auth_audit_log`) for login successes, failures, and role changes.
  - [x] Done when: failed and successful logins both produce real, queryable log entries.

---

## Phase 6: Proactive Weather-Triggered Claim Drafting
- [ ] Build scheduled Open-Meteo monitoring job for severe weather.
- [ ] Define triggering event thresholds for automated claim drafts.
- [ ] Implement PostGIS spatial query to match farms to severe weather events.
- [ ] Add `pending_farmer_confirmation` claim status and logic.
- [ ] Build farmer in-app notification system for draft claims.
- [ ] Implement GPS-verified conversion flow from draft to `submitted` claim.
- [ ] **6.1 — Weather Monitoring Job (Detection Only)**
  - [ ] Scheduled/background job polling Open-Meteo for severe weather signals across regions with registered farms.
  - [ ] Defined, documented thresholds for a triggering event.
  - [ ] No claim creation yet — detection and logging only.
  - [ ] Done when: the job correctly detects and logs a real severe-weather event using live Open-Meteo data.
- [ ] **6.2 — Affected-Area Farm Matching**
  - [ ] PostGIS spatial query to find farms within a detected event's affected radius.
  - [ ] Still no claim creation — matching and logging only.
  - [ ] Done when: given a test event, the correct set of farms within the affected radius is returned and verified.
- [ ] **6.3 — Draft Claim Creation**
  - [ ] New `pending_farmer_confirmation` status added to the claim status schema.
  - [ ] Draft claims created for matched farms — no photo evidence, pre-filled with location/likely incident type/date.
  - [ ] Draft claims explicitly excluded from all official-facing dashboard queries.
  - [ ] Done when: a draft claim exists with correct status and does not appear on the Official Dashboard.
- [ ] **6.4 — Farmer Notification & Confirmation Flow**
  - [ ] "Pending Confirmation" section added to Farmer PWA's "My Claims" view.
  - [ ] Existing GPS+photo submission flow wired to accept a draft claim ID and convert it to a real `submitted` claim on completion.
  - [ ] Done when: a test draft claim appears in the farmer's UI and converts correctly to `submitted` after GPS+photo completion, then appears on the Official Dashboard.

---

## Phase 7: PMFBY Handoff & Village Pradhan Notification
- [ ] Add village/local-admin unit and Pradhan contact data to schema.
- [ ] Build Verification Certificate generator (structured JSON/PDF).
- [ ] Create endpoint for official certificate export.
- [ ] Build PMFBY batch compilation data export service.
- [ ] Implement Pradhan notification record generation upon batch verification.
- [ ] **7.1 — Schema: Village & Pradhan Contact Data**
  - [ ] `village_contacts` table (or equivalent fields): village name, district, Pradhan name, Pradhan contact info.
  - [ ] Farms/reports linked to their village.
  - [ ] Seeded with realistic test data.
  - [ ] Done when: the table exists, is populated, and a report correctly joins to its village's Pradhan contact.
- [ ] **7.2 — Verification Certificate Generation**
  - [ ] On official claim verification, generate a structured JSON record (claim ID, farmer details, crop/incident type, AI confidence breakdown, evidence reference, weather correlation, official's decision + remarks, timestamp).
  - [ ] `GET /api/reports/{id}/certificate` endpoint added.
  - [ ] Done when: verifying a test claim produces a real certificate with real data, retrievable via the endpoint.
- [ ] **7.3 — Batch Compilation for PMFBY Handoff**
  - [ ] Endpoint/job compiling newly-verified claims into a batch dataset structured for PMFBY office handoff — data export only, no payment/disbursement logic.
  - [ ] Done when: a test batch compilation produces a correct dataset of verified claims.
- [ ] **7.4 — Pradhan Notification Record**
  - [ ] Notification record generated and associated with the correct village's Pradhan when a farmer's claim is added to a verified batch — in-app/DB record only, no real SMS/email integration in this phase.
  - [ ] Done when: a test batch compilation produces a correctly-associated Pradhan notification record.

*(Note: AI auto-judgment thresholds established in Phase 2—auto-approve ≥80-85%, auto-reject ≤30-40%—continue to govern claim routing and do not require duplication.)*
