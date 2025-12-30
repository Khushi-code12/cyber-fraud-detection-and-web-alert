# FraudSense API Documentation

## Overview

Complete API reference for FraudSense backend. All endpoints require authentication via JWT tokens (except `/auth/login` and `/auth/signup`).

## Base URL

- **Development**: `http://localhost:8000`
- **Production**: `https://api.fraudsense.com` (example)

## Authentication

### JWT Token Authentication

All protected endpoints require a valid JWT token in the `Authorization` header:

```
Authorization: Bearer <access_token>
```

Tokens expire after 24 hours. Use the refresh endpoint to obtain a new token.

---

## Authentication Endpoints

### 1. User Signup

**Endpoint**: `POST /signup`

**Description**: Register a new user account

**Request**:
```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response (200 - Success)**:
```json
{
  "success": true,
  "message": "User created successfully",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "role": "user"
  }
}
```

**Error Responses**:
- `409 Conflict`: User already exists
- `422 Unprocessable Entity`: Invalid email format or password too short

---

### 2. User Login

**Endpoint**: `POST /auth/login`

**Description**: Authenticate user and receive JWT access token

**Request**:
```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response (200 - Success)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "role": "user"
  }
}
```

**Error Responses**:
- `401 Unauthorized`: Invalid credentials
- `422 Unprocessable Entity`: Missing required fields

**Notes**:
- Token expires in 24 hours (86400 seconds)
- Store token in secure storage (httpOnly cookie or secure localStorage)
- Include token in `Authorization` header for subsequent requests

---

### 3. Refresh Token

**Endpoint**: `POST /auth/refresh`

**Description**: Obtain a new access token using current token

**Headers**:
```
Authorization: Bearer <current_access_token>
```

**Response (200 - Success)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400
}
```

**Error Responses**:
- `401 Unauthorized`: Invalid or expired token

---

### 4. User Logout

**Endpoint**: `POST /auth/logout`

**Description**: Invalidate current JWT token

**Headers**:
```
Authorization: Bearer <access_token>
```

**Response (200 - Success)**:
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

**Error Responses**:
- `401 Unauthorized`: Invalid token

**Notes**:
- Token is added to blacklist and cannot be used again
- Client should clear stored token after logout

---

## Analysis Endpoints

### 5. Analyze Message

**Endpoint**: `POST /analyze`

**Description**: Analyze a message for fraud indicators

**Headers**:
```
Authorization: Bearer <access_token>
```

**Request**:
```json
{
  "text": "Click here now to win $1000! Limited time offer!"
}
```

**Response (200 - Success)**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "550e8400-e29b-41d4-a716-446655440001",
  "text": "Click here now to win $1000! Limited time offer!",
  "score": 85,
  "risk_level": "High Risk",
  "reasons": [
    "Urgency-based language detected",
    "Reward language detected",
    "Suspicious link indicators"
  ],
  "timestamp": "2024-01-15T10:30:00Z",
  "detection_rules": {
    "urgency": true,
    "reward": true,
    "links": true,
    "crypto_scam": false,
    "romance_scam": false,
    "job_scam": false,
    "investment_fraud": false
  }
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `422 Unprocessable Entity`: Text too long (max 1000 characters) or empty
- `429 Too Many Requests`: Rate limit exceeded

**Rate Limiting**:
- 100 requests per hour per user
- 10 requests per minute per user
- Returns `Retry-After` header when limit exceeded

---

## Admin Endpoints

### 6. Get Admin Dashboard

**Endpoint**: `GET /admin/dashboard`

**Description**: Get system statistics and health status (Admin only)

**Headers**:
```
Authorization: Bearer <admin_access_token>
```

**Response (200 - Success)**:
```json
{
  "system_stats": {
    "total_users": 1250,
    "total_analyses": 45320,
    "fraud_detection_rate": 0.32,
    "average_response_time": 145.5
  },
  "recent_activity": [
    {
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "action": "analyze",
      "timestamp": "2024-01-15T10:30:00Z",
      "status": "success"
    }
  ],
  "system_health": {
    "database_status": "healthy",
    "api_status": "healthy",
    "cache_status": "healthy"
  }
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `403 Forbidden`: User is not an admin

---

### 7. List Users

**Endpoint**: `GET /admin/users`

**Description**: Get paginated list of all users (Admin only)

**Headers**:
```
Authorization: Bearer <admin_access_token>
```

**Query Parameters**:
- `page` (optional, default: 1): Page number
- `per_page` (optional, default: 20): Items per page
- `search` (optional): Search by email

**Response (200 - Success)**:
```json
{
  "users": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "email": "user@example.com",
      "created_at": "2024-01-10T08:00:00Z",
      "last_login": "2024-01-15T10:30:00Z",
      "total_analyses": 125,
      "status": "active"
    }
  ],
  "total_count": 1250,
  "page": 1,
  "per_page": 20,
  "total_pages": 63
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `403 Forbidden`: User is not an admin

---

### 8. Get User Details

**Endpoint**: `GET /admin/users/{user_id}`

**Description**: Get detailed information about a specific user (Admin only)

**Headers**:
```
Authorization: Bearer <admin_access_token>
```

**Path Parameters**:
- `user_id`: UUID of the user

**Response (200 - Success)**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "created_at": "2024-01-10T08:00:00Z",
  "last_login": "2024-01-15T10:30:00Z",
  "total_analyses": 125,
  "status": "active",
  "recent_analyses": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440001",
      "text": "Sample message",
      "score": 75,
      "risk_level": "Suspicious",
      "timestamp": "2024-01-15T10:30:00Z"
    }
  ],
  "notification_preferences": {
    "email_enabled": true,
    "high_risk_alerts": true,
    "daily_digest": true
  }
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `403 Forbidden`: User is not an admin
- `404 Not Found`: User not found

---

### 9. Disable User

**Endpoint**: `POST /admin/users/{user_id}/disable`

**Description**: Disable a user account (Admin only)

**Headers**:
```
Authorization: Bearer <admin_access_token>
```

**Path Parameters**:
- `user_id`: UUID of the user

**Response (200 - Success)**:
```json
{
  "success": true,
  "message": "User disabled successfully",
  "user_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `403 Forbidden`: User is not an admin
- `404 Not Found`: User not found

---

### 10. Reset User Password

**Endpoint**: `POST /admin/users/{user_id}/reset-password`

**Description**: Reset a user's password (Admin only)

**Headers**:
```
Authorization: Bearer <admin_access_token>
```

**Path Parameters**:
- `user_id`: UUID of the user

**Request**:
```json
{
  "new_password": "newSecurePassword123"
}
```

**Response (200 - Success)**:
```json
{
  "success": true,
  "message": "Password reset successfully",
  "user_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `403 Forbidden`: User is not an admin
- `404 Not Found`: User not found
- `422 Unprocessable Entity`: Invalid password format

---

## Analytics Endpoints

### 11. Get Fraud Trends

**Endpoint**: `GET /analytics/trends`

**Description**: Get fraud trends over a date range

**Headers**:
```
Authorization: Bearer <access_token>
```

**Query Parameters**:
- `start_date` (required): Start date (YYYY-MM-DD)
- `end_date` (required): End date (YYYY-MM-DD)
- `granularity` (optional, default: daily): daily, weekly, or monthly

**Response (200 - Success)**:
```json
{
  "fraud_trends": [
    {
      "date": "2024-01-15",
      "total_analyses": 125,
      "high_risk_count": 32,
      "suspicious_count": 45,
      "safe_count": 48
    }
  ],
  "summary": {
    "total_analyses": 1250,
    "high_risk_percentage": 25.6,
    "suspicious_percentage": 36.0,
    "safe_percentage": 38.4
  },
  "time_period": {
    "start_date": "2024-01-01",
    "end_date": "2024-01-15"
  }
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `422 Unprocessable Entity`: Invalid date format

---

### 12. Get Threat Analysis

**Endpoint**: `GET /analytics/threats`

**Description**: Get analysis of fraud threat categories

**Headers**:
```
Authorization: Bearer <access_token>
```

**Query Parameters**:
- `start_date` (required): Start date (YYYY-MM-DD)
- `end_date` (required): End date (YYYY-MM-DD)

**Response (200 - Success)**:
```json
{
  "threats": [
    {
      "category": "Cryptocurrency Scam",
      "count": 156,
      "percentage": 12.5,
      "trend": "up"
    },
    {
      "category": "Romance Scam",
      "count": 89,
      "percentage": 7.1,
      "trend": "stable"
    },
    {
      "category": "Job Offer Scam",
      "count": 234,
      "percentage": 18.7,
      "trend": "down"
    },
    {
      "category": "Investment Fraud",
      "count": 145,
      "percentage": 11.6,
      "trend": "up"
    }
  ],
  "total_analyses": 1250
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `422 Unprocessable Entity`: Invalid date format

---

### 13. Generate Report

**Endpoint**: `GET /analytics/report`

**Description**: Generate a downloadable analytics report

**Headers**:
```
Authorization: Bearer <access_token>
```

**Query Parameters**:
- `start_date` (required): Start date (YYYY-MM-DD)
- `end_date` (required): End date (YYYY-MM-DD)
- `format` (optional, default: pdf): pdf or csv

**Response (200 - Success)**:
- Returns file download (PDF or CSV)
- Content-Type: application/pdf or text/csv
- Content-Disposition: attachment; filename="report.pdf"

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `422 Unprocessable Entity`: Invalid date format or format type

---

## Notification Endpoints

### 14. Get Notification Preferences

**Endpoint**: `GET /notifications/preferences`

**Description**: Get user's notification preferences

**Headers**:
```
Authorization: Bearer <access_token>
```

**Response (200 - Success)**:
```json
{
  "email_enabled": true,
  "sms_enabled": false,
  "high_risk_alerts": true,
  "daily_digest": true,
  "email_address": "user@example.com",
  "phone_number": null
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token

---

### 15. Update Notification Preferences

**Endpoint**: `PUT /notifications/preferences`

**Description**: Update user's notification preferences

**Headers**:
```
Authorization: Bearer <access_token>
```

**Request**:
```json
{
  "email_enabled": true,
  "sms_enabled": false,
  "high_risk_alerts": true,
  "daily_digest": true,
  "email_address": "newemail@example.com",
  "phone_number": "+1234567890"
}
```

**Response (200 - Success)**:
```json
{
  "success": true,
  "message": "Preferences updated successfully",
  "preferences": {
    "email_enabled": true,
    "sms_enabled": false,
    "high_risk_alerts": true,
    "daily_digest": true,
    "email_address": "newemail@example.com",
    "phone_number": "+1234567890"
  }
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `422 Unprocessable Entity`: Invalid email or phone format

---

## Export Endpoints

### 16. Export Analyses

**Endpoint**: `POST /export/analyses`

**Description**: Export user's analyses in CSV or PDF format

**Headers**:
```
Authorization: Bearer <access_token>
```

**Request**:
```json
{
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "risk_levels": ["High Risk", "Suspicious"],
  "format": "csv"
}
```

**Response (200 - Success)**:
- Returns file download (CSV or PDF)
- Content-Type: text/csv or application/pdf
- Content-Disposition: attachment; filename="analyses.csv"

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `422 Unprocessable Entity`: Invalid date format or risk level

---

## Audit Log Endpoints

### 17. Get Audit Logs

**Endpoint**: `GET /audit/logs`

**Description**: Get audit logs (Admin only)

**Headers**:
```
Authorization: Bearer <admin_access_token>
```

**Query Parameters**:
- `user_id` (optional): Filter by user ID
- `action` (optional): Filter by action type
- `start_date` (optional): Start date (YYYY-MM-DD)
- `end_date` (optional): End date (YYYY-MM-DD)
- `page` (optional, default: 1): Page number
- `per_page` (optional, default: 50): Items per page

**Response (200 - Success)**:
```json
{
  "logs": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "user_id": "550e8400-e29b-41d4-a716-446655440001",
      "action": "analyze",
      "resource_type": "analysis",
      "resource_id": "550e8400-e29b-41d4-a716-446655440002",
      "timestamp": "2024-01-15T10:30:00Z",
      "ip_address": "192.168.1.1",
      "status": "success",
      "details": {
        "risk_score": 85,
        "risk_level": "High Risk"
      }
    }
  ],
  "total_count": 5000,
  "page": 1,
  "per_page": 50,
  "total_pages": 100
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `403 Forbidden`: User is not an admin

---

## Monitoring Endpoints

### 18. Get Performance Metrics

**Endpoint**: `GET /monitoring/metrics`

**Description**: Get system performance metrics (Admin only)

**Headers**:
```
Authorization: Bearer <admin_access_token>
```

**Response (200 - Success)**:
```json
{
  "page_load_time": 245.5,
  "api_response_time": 145.3,
  "database_query_time": 85.2,
  "cache_hit_rate": 0.78,
  "error_rate": 0.002,
  "active_users": 342,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid token
- `403 Forbidden`: User is not an admin

---

## Health Check Endpoint

### 19. Health Check

**Endpoint**: `GET /health`

**Description**: Check API service health (No authentication required)

**Response (200 - Success)**:
```json
{
  "status": "ok",
  "timestamp": "2024-01-15T10:30:00Z",
  "version": "2.0.0"
}
```

---

## Rate Limiting

All endpoints (except `/health`) are subject to rate limiting:

- **Per User**: 100 requests per hour
- **Per IP**: 1000 requests per hour
- **Burst**: 10 requests per minute

When rate limit is exceeded, the API returns:

```
HTTP/1.1 429 Too Many Requests
Retry-After: 3600
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1705318200
```

---

## Error Handling

All error responses follow this format:

```json
{
  "detail": "Error message describing what went wrong",
  "status_code": 400,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Common HTTP Status Codes

- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Missing or invalid authentication
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `409 Conflict`: Resource already exists
- `422 Unprocessable Entity`: Validation error
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error

---

## Authentication Best Practices

1. **Store tokens securely**: Use httpOnly cookies or secure localStorage
2. **Refresh tokens regularly**: Refresh before expiration
3. **Use HTTPS**: Always use HTTPS in production
4. **Include token in requests**: Add `Authorization: Bearer <token>` header
5. **Handle token expiration**: Implement automatic refresh logic
6. **Logout properly**: Call logout endpoint to invalidate token

---

## Pagination

Endpoints that return lists support pagination:

- `page`: Current page number (default: 1)
- `per_page`: Items per page (default: 20, max: 100)

Response includes:
- `total_count`: Total number of items
- `page`: Current page
- `per_page`: Items per page
- `total_pages`: Total number of pages

---

## Filtering and Searching

Endpoints support filtering and searching:

- `search`: Search by text (email, name, etc.)
- `start_date`: Filter by start date
- `end_date`: Filter by end date
- `status`: Filter by status
- `risk_level`: Filter by risk level

---

## Versioning

Current API version: **2.0.0**

The API uses semantic versioning. Breaking changes will increment the major version.

---

## Support

For API support and issues, contact: support@fraudsense.com
