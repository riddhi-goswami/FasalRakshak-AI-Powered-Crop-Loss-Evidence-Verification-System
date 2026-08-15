# SECURITY POLICY & DATA INTEGRITY: FasalRakshak

## 1. Authentication & Role-Based Access Control (RBAC)
* **Farmer Role**: Authorized to submit new loss reports and view status of owned claims.
* **Official Role**: Authorized to inspect loss reports within assigned district jurisdiction and update claim status.
* **Admin Role**: System configuration, user management, and AI threshold parameters.

---

## 2. Evidence Integrity & Fraud Prevention
* **EXIF Geotag Verification**: Extract and compare image EXIF latitude/longitude against reported farm location.
* **Perceptual Image Hash Audit**: Store 64-bit `pHash` for every uploaded image to detect cross-claim photo reuse.
* **Presigned Storage Access**: Store raw media files in S3/MinIO bucket with expiring presigned URLs.

---

## 3. Vulnerability Reporting
Please report security vulnerabilities or data integrity issues to the development team lead.
