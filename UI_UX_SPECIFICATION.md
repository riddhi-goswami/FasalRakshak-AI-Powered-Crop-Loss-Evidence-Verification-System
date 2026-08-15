# UI / UX SPECIFICATION: FasalRakshak

## 1. Design System & Aesthetics
* **Color Palette**: Dark Slate background (`#020617`), Emerald primary accents (`#10b981`), Teal secondary highlights (`#14b8a6`), Amber warning signals (`#f59e0b`), Rose critical alert indicators (`#f43f5e`).
* **Typography**: Modern Sans (`Inter` / `Outfit`).
* **Visual Style**: Glassmorphic cards (`backdrop-blur-md`), subtle borders (`border-slate-800`), dark theme with high-contrast text for outdoor visibility.

---

## 2. Farmer Mobile Interface (PWA View)
* **Step 1: Farm & Crop Selection**: Dropdown selectors for registered crop (Wheat, Rice, Cotton, etc.) and loss cause (Inundation, Hailstorm, Drought, Pest).
* **Step 2: Guided Camera Capture**: Direct HTML5 camera trigger displaying live geotag status (GPS Latitude/Longitude) and blur indicator before upload.
* **Step 3: Offline Queue**: Instant confirmation feedback with offline synchronization status indicator.

---

## 3. Official Verification Dashboard (Desktop View)
* **Sidebar Inbox**: Searchable list of pending loss reports displaying farmer name, location, crop type, and AI Confidence Score pill.
* **Evidence Inspector Workspace**:
  - Full-resolution photo preview with EXIF verification badge.
  - Interactive AI Score Gauges (Quality Score, Weather Correlation, Vision Confidence).
  - Anomaly Audit Drawer alerting duplicate image hash reuse or location spoofing.
  - Action Control Bar: "Verify & Approve", "Reject Claim", or "Request Field Audit" buttons with required audit notes.
