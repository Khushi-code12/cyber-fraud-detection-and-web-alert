# Design Document: FraudSense Enhancements

## Overview

This design outlines strategic enhancements to the FraudSense platform that build on the existing solid foundation. The enhancements focus on security (JWT auth, rate limiting), operational capabilities (admin dashboard, audit logging), user experience (notifications, analytics, data export), and system scalability (database optimization, performance monitoring).

All enhancements are designed to integrate seamlessly with existing features without breaking changes.

## Architecture

### Enhanced System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (Next.js)                       │
├─────────────────────────────────────────────────────────────┤
│  • Existing Pages (Dashboard, Analysis, etc.)               │
│  • NEW: Admin Dashboard                                      │
│  • NEW: Analytics & Reports Page                            │
│  • NEW: Data Export Interface                               │
│  • NEW: Notification Preferences                            │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  API Gateway & Middleware                    │
├─────────────────────────────────────────────────────────────┤
│  • JWT Authentication Middleware                            │
│  • Rate Limiting Middleware                                 │
│  • Request Logging Middleware                               │
│  • Error Handling Middleware                                │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  Backend Services (FastAPI)                  │
├─────────────────────────────────────────────────────────────┤
│  • Authentication Service (JWT tokens)                      │
│  • Analysis Service (Enhanced fraud detection)              │
│  • Admin Service (User management, analytics)               │
│  • Notification Service (Email alerts)                      │
│  • Analytics Service (Trends, reports)                      │
│  • Export Service (CSV, PDF generation)                     │
│  • Audit Service (Logging all actions)                      │
│  • Performance Service (Metrics collection)                 │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    Data Layer                                │
├─────────────────────────────────────────────────────────────┤
│  • PostgreSQL Database (Production)                         │
│  • Redis Cache (Performance)                                │
│  • Audit Log Storage                                        │
│  • Analytics Data Warehouse                                 │
└─────────────────────────────────────────────────────────────┘
```

## Components and Interfaces

### 1. JWT Authentication System

```typescript
// Enhanced Authentication Flow
interface JWTPayload {
  user_id: string;
  email: string;
  role: 'user' | 'admin';
  iat: number;  // issued at
  exp: number;  // expiration (24 hours)
}

interface AuthResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: {
    id: string;
    email: string;
    role: string;
  };
}

// Backend Implementation
@app.post("/auth/login")
async def login(credentials: LoginCredentials) -> AuthResponse:
  # Verify credentials
  # Generate JWT token with 24-hour expiration
  # Return token and user info

@app.post("/auth/refresh")
async def refresh_token(refresh_token: str) -> AuthResponse:
  # Validate refresh token
  # Issue new access token
  # Return new token

@app.post("/auth/logout")
async def logout(token: str) -> dict:
  # Invalidate token (add to blacklist)
  # Return success response
```

### 2. Rate Limiting System

```typescript
// Rate Limiting Configuration
interface RateLimitConfig {
  requests_per_hour: int = 100;
  requests_per_minute: int = 10;
  burst_size: int = 5;
}

// Rate Limit Response
interface RateLimitResponse {
  remaining: int;
  reset_at: datetime;
  retry_after: int;
}

// Middleware Implementation
class RateLimitMiddleware:
  def __call__(self, request: Request) -> Response:
    user_id = request.user.id
    ip_address = request.client.host
    
    # Check rate limits for both user and IP
    if user_exceeded_limit(user_id) or ip_exceeded_limit(ip_address):
      return Response(
        status_code=429,
        headers={
          "Retry-After": calculate_retry_after(),
          "X-RateLimit-Remaining": 0,
          "X-RateLimit-Reset": reset_timestamp
        }
      )
    
    # Track request
    track_request(user_id, ip_address)
    return next_middleware(request)
```

### 3. Admin Dashboard

```typescript
// Admin Dashboard Data Models
interface AdminDashboardData {
  system_stats: {
    total_users: int;
    total_analyses: int;
    fraud_detection_rate: float;
    average_response_time: float;
  };
  recent_activity: Activity[];
  user_list: User[];
  system_health: {
    database_status: string;
    api_status: string;
    cache_status: string;
  };
}

interface UserManagement {
  users: User[];
  total_count: int;
  page: int;
  per_page: int;
}

// Admin API Endpoints
@app.get("/admin/dashboard")
async def get_admin_dashboard(current_user: User) -> AdminDashboardData:
  # Verify admin role
  # Collect system statistics
  # Return dashboard data

@app.get("/admin/users")
async def list_users(page: int = 1, per_page: int = 20) -> UserManagement:
  # Paginate users
  # Return user list with statistics

@app.get("/admin/users/{user_id}")
async def get_user_details(user_id: str) -> UserDetails:
  # Get user profile
  # Get user's analysis history
  # Get user's activity log
  # Return detailed user information

@app.post("/admin/users/{user_id}/disable")
async def disable_user(user_id: str) -> dict:
  # Disable user account
  # Log action
  # Return success response
```

### 4. Notification Service

```typescript
// Notification Models
interface NotificationPreferences {
  user_id: string;
  email_enabled: bool;
  sms_enabled: bool;
  high_risk_alerts: bool;
  daily_digest: bool;
  email_address: string;
  phone_number: string;
}

interface EmailNotification {
  to: string;
  subject: string;
  body: string;
  message_preview: string;
  risk_score: int;
  risk_level: string;
  timestamp: datetime;
}

// Notification Service Implementation
class NotificationService:
  async def send_high_risk_alert(analysis_result: AnalysisResult):
    user = get_user(analysis_result.user_id)
    prefs = get_notification_preferences(user.id)
    
    if prefs.email_enabled and prefs.high_risk_alerts:
      email = EmailNotification(
        to=user.email,
        subject=f"⚠️ High Risk Message Detected",
        body=format_email_body(analysis_result),
        message_preview=analysis_result.text[:100],
        risk_score=analysis_result.score,
        risk_level=analysis_result.risk_level,
        timestamp=datetime.now()
      )
      await send_email(email)
    
    # Log notification sent
    log_notification(user.id, analysis_result.id)

  async def send_daily_digest(user_id: str):
    # Get user's analyses from last 24 hours
    # Summarize findings
    # Send digest email
```

### 5. Analytics and Reporting Engine

```typescript
// Analytics Models
interface AnalyticsData {
  fraud_trends: TrendData[];
  top_threats: ThreatCategory[];
  risk_distribution: RiskDistribution;
  user_statistics: UserStats;
  time_period: {
    start_date: date;
    end_date: date;
  };
}

interface TrendData {
  date: date;
  total_analyses: int;
  high_risk_count: int;
  suspicious_count: int;
  safe_count: int;
}

interface ThreatCategory {
  category: string;
  count: int;
  percentage: float;
  trend: 'up' | 'down' | 'stable';
}

// Analytics API Endpoints
@app.get("/analytics/trends")
async def get_fraud_trends(
  start_date: date,
  end_date: date,
  granularity: str = 'daily'  # daily, weekly, monthly
) -> AnalyticsData:
  # Query analyses within date range
  # Aggregate by granularity
  # Calculate trends
  # Return analytics data

@app.get("/analytics/threats")
async def get_threat_analysis(
  start_date: date,
  end_date: date
) -> list[ThreatCategory]:
  # Analyze fraud categories
  # Calculate percentages
  # Determine trends
  # Return threat analysis

@app.get("/analytics/report")
async def generate_report(
  start_date: date,
  end_date: date,
  format: str = 'pdf'  # pdf, csv
) -> bytes:
  # Collect all analytics data
  # Format as PDF or CSV
  # Return file
```

### 6. Data Export Service

```typescript
// Export Models
interface ExportRequest {
  user_id: string;
  start_date: date;
  end_date: date;
  risk_levels: list[str];  # ['Safe', 'Suspicious', 'High Risk']
  format: str;  # 'csv', 'pdf'
}

interface ExportData {
  analyses: Analysis[];
  summary: {
    total_count: int;
    high_risk_count: int;
    suspicious_count: int;
    safe_count: int;
    average_score: float;
  };
}

// Export Service Implementation
class ExportService:
  async def export_to_csv(export_request: ExportRequest) -> bytes:
    # Query analyses matching criteria
    # Format as CSV
    # Return CSV file
    
  async def export_to_pdf(export_request: ExportRequest) -> bytes:
    # Query analyses matching criteria
    # Generate PDF with formatting
    # Include summary page
    # Include charts and statistics
    # Return PDF file

@app.post("/export/analyses")
async def export_analyses(request: ExportRequest) -> FileResponse:
  # Validate request
  # Generate export file
  # Return file for download
```

### 7. Audit Logging System

```typescript
// Audit Log Models
interface AuditLog {
  id: string;
  user_id: string;
  action: string;
  resource_type: string;
  resource_id: string;
  timestamp: datetime;
  ip_address: string;
  status: 'success' | 'failure';
  details: dict;
}

// Audit Service
class AuditService:
  async def log_action(
    user_id: str,
    action: str,
    resource_type: str,
    resource_id: str,
    status: str,
    details: dict = None
  ):
    log_entry = AuditLog(
      user_id=user_id,
      action=action,
      resource_type=resource_type,
      resource_id=resource_id,
      timestamp=datetime.now(),
      ip_address=get_client_ip(),
      status=status,
      details=details
    )
    # Store in immutable audit log
    await store_audit_log(log_entry)

@app.get("/audit/logs")
async def get_audit_logs(
  user_id: str = None,
  action: str = None,
  start_date: date = None,
  end_date: date = None,
  page: int = 1
) -> list[AuditLog]:
  # Query audit logs with filters
  # Return paginated results
```

### 8. Enhanced Fraud Detection Rules

```python
# Enhanced Fraud Detector
class EnhancedFraudDetector:
  
  # Cryptocurrency Scam Patterns
  CRYPTO_KEYWORDS = {
    'bitcoin', 'ethereum', 'crypto', 'blockchain', 'wallet',
    'mining', 'trading', 'exchange', 'coin', 'token'
  }
  
  # Romance Scam Indicators
  ROMANCE_KEYWORDS = {
    'love', 'sweetheart', 'darling', 'miss you', 'lonely',
    'relationship', 'marriage', 'trust', 'forever'
  }
  
  # Job Offer Scam Patterns
  JOB_KEYWORDS = {
    'job', 'employment', 'hiring', 'position', 'salary',
    'work from home', 'easy money', 'quick cash'
  }
  
  # Investment Fraud Patterns
  INVESTMENT_KEYWORDS = {
    'invest', 'return', 'profit', 'guaranteed', 'double',
    'triple', 'stock', 'fund', 'portfolio', 'dividend'
  }
  
  def detect_crypto_scam(self, text: str) -> tuple[int, str]:
    # Check for crypto keywords + urgency + money request
    # Return score and confidence
    
  def detect_romance_scam(self, text: str) -> tuple[int, str]:
    # Check for emotional manipulation + money request
    # Return score and confidence
    
  def detect_job_scam(self, text: str) -> tuple[int, str]:
    # Check for job offer + upfront payment request
    # Return score and confidence
    
  def detect_investment_fraud(self, text: str) -> tuple[int, str]:
    # Check for guaranteed returns + urgency
    # Return score and confidence
```

### 9. Database Optimization

```python
# Database Indexes
CREATE INDEX idx_user_id ON analyses(user_id);
CREATE INDEX idx_timestamp ON analyses(timestamp);
CREATE INDEX idx_risk_level ON analyses(risk_level);
CREATE INDEX idx_user_email ON users(email);
CREATE INDEX idx_audit_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_timestamp ON audit_logs(timestamp);

# Connection Pooling
class DatabasePool:
  def __init__(self, min_size=5, max_size=20):
    self.pool = create_pool(
      min_size=min_size,
      max_size=max_size,
      database_url=DATABASE_URL
    )
  
  async def get_connection(self):
    return await self.pool.acquire()

# Query Caching
class QueryCache:
  def __init__(self, ttl=3600):
    self.cache = {}
    self.ttl = ttl
  
  async def get_or_fetch(self, query_key, fetch_func):
    if query_key in self.cache:
      return self.cache[query_key]
    
    result = await fetch_func()
    self.cache[query_key] = result
    # Set expiration
    return result
```

### 10. Performance Monitoring

```typescript
// Performance Metrics
interface PerformanceMetrics {
  page_load_time: float;
  api_response_time: float;
  database_query_time: float;
  cache_hit_rate: float;
  error_rate: float;
  active_users: int;
}

// Performance Monitoring Service
class PerformanceMonitor:
  async def track_page_load(page_name: str, load_time: float):
    # Store metric
    # Check if exceeds threshold
    # Alert if necessary
    
  async def track_api_response(endpoint: str, response_time: float):
    # Store metric
    # Identify slow endpoints
    # Generate recommendations
    
  async def get_performance_dashboard() -> PerformanceMetrics:
    # Aggregate metrics
    # Calculate averages
    # Return dashboard data

@app.get("/monitoring/metrics")
async def get_performance_metrics() -> PerformanceMetrics:
  # Return current performance metrics
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system.*

### Property 1: JWT Token Validity
*For any* valid JWT token, the token should be accepted by the authentication middleware and the user should be able to access protected resources.
**Validates: Requirements 1.1, 1.2**

### Property 2: Rate Limit Enforcement
*For any* user exceeding the rate limit threshold, subsequent requests should be rejected with 429 status code and retry-after header.
**Validates: Requirements 2.1, 2.2**

### Property 3: Admin Access Control
*For any* non-admin user attempting to access admin endpoints, the request should be rejected with 403 Forbidden status.
**Validates: Requirements 3.1, 3.2**

### Property 4: Notification Delivery
*For any* high-risk analysis, if notifications are enabled, an email should be sent to the user within 5 minutes.
**Validates: Requirements 4.1, 4.2**

### Property 5: Analytics Data Consistency
*For any* date range query, the analytics data should be consistent with the underlying analysis records.
**Validates: Requirements 5.1, 5.2**

### Property 6: Data Export Completeness
*For any* export request, all analyses matching the filter criteria should be included in the export file.
**Validates: Requirements 6.1, 6.2**

### Property 7: Audit Log Immutability
*For any* audit log entry, once written, it should not be modifiable or deletable.
**Validates: Requirements 7.1, 7.2**

### Property 8: Performance Monitoring Accuracy
*For any* API request, the performance metrics should be accurately recorded and available in the monitoring dashboard.
**Validates: Requirements 8.1, 8.2**

### Property 9: Enhanced Detection Accuracy
*For any* message containing cryptocurrency scam indicators, the fraud detector should assign a higher risk score than messages without such indicators.
**Validates: Requirements 9.1, 9.2**

### Property 10: Database Query Performance
*For any* indexed query, the response time should be less than 100ms for datasets up to 1 million records.
**Validates: Requirements 10.1, 10.2**

## Error Handling

### Authentication Errors
- Invalid credentials → 401 Unauthorized
- Expired token → 401 Unauthorized with refresh token option
- Missing token → 401 Unauthorized
- Invalid token format → 401 Unauthorized

### Rate Limiting Errors
- Rate limit exceeded → 429 Too Many Requests with Retry-After header
- Invalid rate limit configuration → 500 Internal Server Error

### Authorization Errors
- Insufficient permissions → 403 Forbidden
- Admin-only endpoint → 403 Forbidden for non-admins

### Notification Errors
- Invalid email address → Log error, skip notification
- Email service unavailable → Retry with exponential backoff
- User preferences not found → Use defaults

### Export Errors
- Invalid date range → 400 Bad Request
- No data matching criteria → Return empty export
- File generation failed → 500 Internal Server Error

### Database Errors
- Connection pool exhausted → Queue request, retry
- Query timeout → Return partial results or error
- Transaction conflict → Retry with backoff

## Testing Strategy

### Unit Tests
- JWT token generation and validation
- Rate limit calculation and enforcement
- Notification preference management
- Export file generation
- Audit log recording

### Integration Tests
- Complete authentication flow (login → token → access → logout)
- Rate limiting across multiple requests
- Admin dashboard data aggregation
- Notification delivery end-to-end
- Export and download workflow

### Property-Based Tests
- JWT tokens always validate correctly
- Rate limits always enforce correctly
- Admin access always controlled properly
- Notifications always deliver on time
- Exports always contain correct data
- Audit logs always immutable
- Performance metrics always accurate

### Performance Tests
- Database query performance with indexes
- API response time under load
- Cache hit rate optimization
- Email sending throughput
- Export file generation speed

The testing strategy ensures all enhancements work correctly and integrate seamlessly with existing features.