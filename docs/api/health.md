# Health & Version APIs

## Purpose

Provide service liveness, readiness, and version metadata for monitoring, load balancer health checks, and client-side capability discovery. These endpoints are unauthenticated and designed to always return a response unless the application is completely down.

## Endpoints

| Method | Path | Summary |
|--------|------|---------|
| `GET` | `/api/v1/health` | Full health check — application status + database connectivity |
| `GET` | `/api/v1/` | Root service metadata |
| `GET` | `/api/v1/version` | Application version info |
| `GET` | `/api/v1/version-info` | Detailed version + debug mode metadata |

---

## GET /api/v1/health

Checks database connectivity and returns overall service health.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Service is healthy.",
  "data": {
    "status": "healthy",
    "application": "AeroAssist AI Backend",
    "version": "1.0.0",
    "database": "connected"
  }
}
```

**Response `503 Service Unavailable` (database down):**

```json
{
  "success": false,
  "error_code": "DATABASE_ERROR",
  "message": "A database error occurred.",
  "details": null
}
```

---

## GET /api/v1/

Returns basic application metadata.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "AeroAssist AI backend foundation is running.",
  "data": {
    "application": "AeroAssist AI Backend",
    "version": "1.0.0"
  }
}
```

---

## GET /api/v1/version

Returns application version information.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Application version retrieved successfully.",
  "data": {
    "application": "AeroAssist AI Backend",
    "version": "1.0.0"
  }
}
```

---

## GET /api/v1/version-info

Returns detailed version metadata including debug mode flag.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Detailed version information retrieved successfully.",
  "data": {
    "application": "AeroAssist AI Backend",
    "version": "1.0.0",
    "debug": false
  }
}
```

---

## Error Responses

All endpoints use the standard error envelope:

| HTTP Status | error_code | Typical Cause |
|-------------|------------|---------------|
| `400` | `APPLICATION_ERROR` | Invalid request parameters |
| `422` | `VALIDATION_ERROR` | Request body validation failure |
| `500` | `INTERNAL_SERVER_ERROR` | Unexpected server failure |
| `500` | `DATABASE_ERROR` | Database connection failure |

## Business Rules

- These endpoints are **not rate-limited** and should be used for load-balancer health probes.
- The `GET /api/v1/health` endpoint performs a live database ping; if the database is unreachable it returns `503`.
- The remaining endpoints return in-memory metadata only and will respond even if the database is down.
