# TESTING STRATEGY: FasalRakshak

## 1. Backend Testing
- **Unit Tests**: Test `ImageQualityAnalyzer` blur score calculations with clear vs blurred images.
- **Duplicate Detection Tests**: Verify `compute_phash` produces identical hashes for scaled/resized images.
- **Weather Service Tests**: Validate Open-Meteo API fallback handler when offline.

## 2. API Contract & Integration Tests
- Verify `POST /api/reports/submit` creates valid report record and returns calculated confidence score.
- Verify `PATCH /api/reports/{id}/status` updates claim status and appends audit remarks.

## 3. Frontend Web PWA Tests
- Test responsive layout switching between Farmer Mobile PWA view and Official Desktop Dashboard.
- Validate geotag location permission request flow.
