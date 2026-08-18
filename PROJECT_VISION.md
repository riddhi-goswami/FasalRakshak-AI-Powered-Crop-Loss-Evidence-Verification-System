# PROJECT VISION: FasalRakshak (AI-Powered Crop Loss Evidence & Verification System)

## 1. Executive Summary
FasalRakshak is an AI-powered crop loss evidence collection, correlation, and verification platform designed for Smart India Hackathon (SIH) 2026. The system bridges the critical gap between smallholder farmers reporting crop damage under insurance schemes (like PMFBY) and insurance claim inspectors verifying those losses.

Rather than replacing government or insurance infrastructure, **FasalRakshak serves as an intelligent verification & evidence processing layer**. It leverages AI to auto-judge routine/extreme cases (auto-approving or auto-rejecting claims with very high or very low confidence) while escalating ambiguous claims to officials for manual review. This accelerates verification without making final payment/disbursement actions.

---

## 2. Core Problem Statement
* **Delayed Claim Approvals**: Traditional manual crop damage verification takes weeks or months due to field inspection backlogs.
* **Evidence Tampering & Fraud**: Reused images, altered timestamps, and mismatched GPS coordinates distort claim validity.
* **Lack of Multi-Modal Verification**: Inspections often rely solely on single photos without cross-referencing weather, disaster timelines, or satellite patterns.

---

## 3. Key Stakeholders & Target Users
1. **Farmers**: Need an intuitive, low-bandwidth, mobile-friendly reporting web app with multi-lingual guidance and offline-first queueing.
2. **Insurance & Loss Verification Officials**: Need a desktop web dashboard with interactive map layers, automated AI confidence scoring, weather event correlation, and full audit logs.
3. **System Administrators**: Manage user roles, regional jurisdiction boundaries, AI model configurations, and fraud threshold parameters.

---

## 4. Key Pillars of FasalRakshak
1. **Guided Evidence Capture**: Captures loss photos along with verified device metadata (GPS latitude/longitude, timestamp).
2. **Computer Vision Loss Assessment**: Fine-tuned vision models for crop identification, damage classification, and severity estimation.
3. **Evidence Quality & Fraud Signal Engine**: Detects blur, low lighting, perceptual image duplication across claims, and location/timestamp spoofing.
4. **Weather & Event Correlation**: Cross-references reported loss time/location with localized meteorological data (rainfall, storm, hail, temperature).
5. **Evidence Intelligence Dashboard**: Provides inspectors with a unified score breakdown (Image Quality + Crop Match + Weather Anomaly + Similarity Audit).
