# API SPECIFICATION: FasalRakshak

## Base URL
`http://localhost:8000/api`

---

## Endpoints

### 1. `GET /api/reports`
* **Description**: Retrieves all submitted loss reports for official inbox.
* **Authentication**: Bearer Token (Role: `official` or `admin`).
* **Response `200 OK`**:
```json
{
  "status": "success",
  "data": [
    {
      "id": "rep-101",
      "farmer_name": "Ramesh Kumar",
      "farmer_phone": "+91 9876543210",
      "village": "Kheri",
      "district": "Karnal",
      "state": "Haryana",
      "crop_type": "Wheat",
      "incident_type": "Inundation / Flood",
      "status": "under_review", // Possible values: 'submitted', 'under_review', 'auto_approved', 'auto_rejected', 'verified', 'rejected', 'more_info_required'
      "priority": "high",
      "confidence_score": 88.5,
      "location": { "lat": 29.6857, "lng": 76.9905 },
      "evidence_image_url": "https://...",
      "ai_assessment": {
        "crop_detected": "Wheat",
        "damage_type": "Waterlogging",
        "damage_percentage": 75.0,
        "quality_score": 92.0,
        "blur_score": 184.2,
        "weather_correlation": 85.0,
        "anomaly_flags": []
      }
    }
  ]
}
```

---

### 2. `POST /api/reports/submit`
* **Description**: Submits a new crop loss report with evidence image.
* **Content-Type**: `multipart/form-data`
* **Form Fields**:
  - `farmer_name` (string)
  - `farmer_phone` (string)
  - `crop_type` (string)
  - `incident_type` (string)
  - `village`, `district`, `state` (string)
  - `lat`, `lng` (float)
  - `file` (binary image)
* **Response `201 Created`**:
```json
{
  "status": "success",
  "message": "Loss report verified & submitted",
  "data": {
    "id": "rep-9a2f1b",
    "confidence_score": 84.5
  }
}
```

---

### 3. `PATCH /api/reports/{report_id}/status`
* **Description**: Official action to approve, reject, or request details. (Officials can override prior AI `auto_approved` or `auto_rejected` decisions).
* **Form Fields**:
  - `status` (string: `verified` | `rejected` | `more_info_required`)
  - `remarks` (string)
* **Response `200 OK`**:
```json
{
  "status": "success",
  "data": {
    "id": "rep-101",
    "status": "verified",
    "remarks": "Approved after inspecting EXIF geotag and weather rainfall match."
  }
}
```
