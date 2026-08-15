# TECHNICAL REQUIREMENTS: FasalRakshak

## 1. Functional Requirements

### 1.1 Farmer Portal (Mobile Responsive Web / PWA)
* **FR-F1**: Farmers can log in using phone number + OTP simulation.
* **FR-F2**: Farmers can view registered farm land boundaries and crops.
* **FR-F3**: Farmers can create a new loss report selecting crop type, incident date/time, and loss cause (Flood, Drought, Hailstorm, Pest, Unseasonal Rain).
* **FR-F4**: Guided image capture requiring camera access with live geotagging (GPS latitude/longitude) and timestamp embedding.
* **FR-F5**: Offline submission queueing using browser `IndexedDB` / `Service Workers` when network connectivity is lost.
* **FR-F6**: Real-time status tracking of submitted claims (Submitted -> Under Review -> Verified / Rejected).

### 1.2 Evidence Intelligence & AI Processing Engine
* **FR-AI1**: **Image Quality Check**: Automated blur detection (Laplacian variance), exposure assessment, and crop visibility validation.
* **FR-AI2**: **Computer Vision Assessment**: AI model predicts crop type, damage severity percentage (0-100%), and damage pattern (inundation, lodging, scorching, pest infestation).
* **FR-AI3**: **Image Duplicate Audit**: Perceptual hashing (pHash / dHash) with `pgvector` nearest-neighbor search to flag identical/similar images submitted across different farms or past dates.
* **FR-AI4**: **Geospatial & Weather Correlation**: Open-Meteo API integration to pull historical weather data for the farm's location on the incident date and evaluate weather anomaly score.
* **FR-AI5**: **Unified Confidence Score**: Composite evidence score calculated from:
  $$\text{Confidence Score} = 0.25 \times Q + 0.35 \times V + 0.25 \times W + 0.15 \times A$$
  where $Q$ is Quality, $V$ is Vision Match, $W$ is Weather Match, and $A$ is Anomaly/Duplicate score.

### 1.3 Official Verification Dashboard
* **FR-O1**: Interactive GIS map displaying pending loss reports color-coded by AI priority and status.
* **FR-O2**: Case detail view showing side-by-side evidence photos, EXIF metadata validation, weather timelines, and AI anomaly alerts.
* **FR-O3**: One-click official action: Approve, Reject, or Request Field Inspection with mandatory audit trail notes.
* **FR-O4**: Export verification summary report in PDF / JSON format.

---

## 2. Non-Functional Requirements
* **NFR-1 (Performance)**: AI inference & evidence scoring pipeline completed under 5 seconds per report.
* **NFR-2 (Usability)**: Multi-lingual UI support (Hindi + English initial baseline).
* **NFR-3 (Security)**: Role-based access control (RBAC), JWT session tokens, and presigned URL access for stored evidence.
