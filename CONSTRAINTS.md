# PROJECT CONSTRAINTS & DEVELOPMENT RULES

## 1. Scope Boundaries (What NOT to Build)
As specified in the Foundation & Technical Blueprint:
1. **DO NOT** build a generic weather app or standalone weather dashboard.
2. **DO NOT** build a generic chatbot without direct integration into crop loss workflows.
3. **DO NOT** build a generic marketplace or crop disease advisor.
4. **DO NOT** replace government claim disbursement/payment infrastructure.
5. **DO NOT** implement unnecessary blockchain or custom IoT hardware for the SIH prototype.

---

## 2. Technical & Coding Constraints
* **Design System**: Rich aesthetics, dark/light harmonious theme, modern typography (Inter / Outfit), glassmorphism cards, zero plain/generic styling.
* **No Dummy Fallbacks**: Full working integrations for API schemas, spatial calculations, and AI inference pipelines.
* **Geospatial Reference**: Always use standard `EPSG:4326` (WGS84) latitude/longitude coordinate reference system.
* **Storage Rules**: Store media files in MinIO / S3; store metadata, presigned paths, and perceptual hashes in PostgreSQL.
