# ERROR HANDLING & STATUS STANDARDS: FasalRakshak

## 1. HTTP Status Code Conventions
* `200 OK`: Request succeeded.
* `201 Created`: Loss report or evidence record successfully created.
* `400 Bad Request`: Missing mandatory form fields or invalid coordinate parameters.
* `401 Unauthorized`: Missing or expired JWT token.
* `404 Not Found`: Report ID or Farm ID not found in database.
* `422 Unprocessable Entity`: Corrupted image payload or unsupported file format.
* `500 Internal Server Error`: AI inference or external API failure.

---

## 2. Standardized Error Response Format
```json
{
  "status": "error",
  "error_code": "ERR_IMAGE_BLURRED",
  "message": "Uploaded evidence image is severely blurred (Laplacian variance < 50.0). Please retake photo.",
  "timestamp": "2026-08-15T16:00:00Z"
}
```
