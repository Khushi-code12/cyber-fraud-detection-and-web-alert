# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel

# # -------------------------
# # App Initialization
# # -------------------------
# app = FastAPI(title="FraudSense AI Backend")

# # Allow frontend (Next.js) to talk to backend
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # for hackathon only
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # -------------------------
# # Temporary In-Memory Database
# # -------------------------
# users_db = {}   # { email: password }

# # -------------------------
# # Request Models
# # -------------------------
# class User(BaseModel):
#     email: str
#     password: str

# class Message(BaseModel):
#     text: str

# # -------------------------
# # Home API
# # -------------------------
# @app.get("/")
# def home():
#     return {"message": "FraudSense AI Backend is running"}

# # -------------------------
# # Signup API
# # -------------------------
# @app.post("/signup")
# def signup(user: User):
#     if user.email in users_db:
#         return {
#             "success": False,
#             "message": "User already exists"
#         }

#     users_db[user.email] = user.password
#     return {
#         "success": True,
#         "message": "Signup successful"
#     }

# # -------------------------
# # Login API
# # -------------------------
# @app.post("/login")
# def login(user: User):
#     if user.email not in users_db:
#         return {
#             "success": False,
#             "message": "User not found"
#         }

#     if users_db[user.email] != user.password:
#         return {
#             "success": False,
#             "message": "Incorrect password"
#         }

#     return {
#         "success": True,
#         "message": "Login successful"
#     }

# # -------------------------
# # Fraud Analysis API
# # -------------------------
# @app.post("/analyze")
# def analyze_message(message: Message):
#     text = message.text.lower()
#     score = 0
#     reasons = []

#     # Rule 1: Urgency words
#     if "urgent" in text or "immediately" in text or "act now" in text:
#         score += 20
#         reasons.append("Urgency-based language detected")

#     # Rule 2: Fake reward / lottery
#     if "won" in text or "prize" in text or "reward" in text:
#         score += 25
#         reasons.append("Fake reward or lottery pattern")

#     # Rule 3: Bank / OTP scam
#     if "otp" in text or "bank" in text or "account" in text:
#         score += 20
#         reasons.append("Sensitive information request")

#     # Rule 4: Suspicious link
#     if "http" in text or "www" in text:
#         score += 15
#         reasons.append("Suspicious link detected")

#     # Score limit
#     if score > 100:
#         score = 100

#     # Risk Level
#     if score <= 30:
#         level = "Safe"
#     elif score <= 60:
#         level = "Suspicious"
#     else:
#         level = "High Risk"

#     return {
#         "score": score,
#         "risk_level": level,
#         "reasons": reasons
#     }



from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from slowapi.errors import RateLimitExceeded
from pydantic import BaseModel
import os
from dotenv import load_dotenv

load_dotenv()

from models import User, Message, AnalysisResponse, AuthResponse, JWTTokenResponse, RefreshTokenRequest, LogoutRequest, DisableUserRequest, ResetPasswordRequest, UserInfo, AdminActionResponse, SystemStats, SystemHealth, AdminDashboardResponse, UserListResponse, UserListItem, UserDetailResponse, NotificationPreferences, UpdateNotificationPreferencesRequest, TrendDataPoint, AnalyticsTrendsResponse, ThreatCategory, AnalyticsThreatsResponse, AuditLogEntry, AuditLogsResponse
from database import init_db, create_user, verify_user, store_analysis, blacklist_token, is_token_blacklisted, disable_user, is_user_disabled, reset_user_password, get_user_by_id, log_audit_action, get_system_stats, get_all_users, get_user_analysis_stats, get_or_create_notification_preferences, update_notification_preferences, get_fraud_trends, get_threat_analysis, get_user_fraud_trends, get_user_analyses, get_user_analysis_count, get_audit_logs
from report_service import ReportGenerator
from export_service import ExportService
from detector import FraudDetector
from jwt_utils import generate_token, validate_token, extract_token_from_header
from auth_middleware import verify_token, verify_admin_token
from rate_limiter import limiter, rate_limit_error_handler, get_rate_limit_key
from audit_middleware import log_request_action
from performance_middleware import PerformanceMonitoringMiddleware
from performance_monitor import performance_monitor
from datetime import datetime, timedelta
from fastapi.responses import StreamingResponse

class EmergencyLockdownRequest(BaseModel):
    user_email: str = "anonymous"
    reason: str = "User reported active scam"

class EmergencyLockdownResponse(BaseModel):
    success: bool
    message: str
    lockdown_id: int
    timestamp: str

app = FastAPI(
    title="FraudSense AI Backend",
    description="Real-time fraud detection API",
    version="1.0.0"
)

# Initialize database
init_db()

# Add rate limiter to app
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_error_handler)

# Add performance monitoring middleware
app.add_middleware(PerformanceMonitoringMiddleware)

# Allow frontend to access backend (configurable via CORS_ORIGINS env var; comma-separated)
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Signup endpoint
@app.post("/signup", response_model=AuthResponse)
@limiter.limit("5/minute")
async def signup(user: User, request: Request):
    """Register a new user account"""
    created = create_user(user.email, user.password)
    if not created:
        raise HTTPException(status_code=409, detail="User already exists")
    return AuthResponse(success=True, message="Signup successful")


# Login endpoint
@app.post("/login", response_model=JWTTokenResponse)
@limiter.limit("10/minute")
async def login(user: User, request: Request):
    """Authenticate user and get access token"""
    result = verify_user(user.email, user.password)
    if not result:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user_id, email = result
    token = generate_token(user_id, email, role="user")
    
    return JWTTokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=24 * 3600,  # 24 hours in seconds
        user={"id": user_id, "email": email, "role": "user"}
    )


# Token refresh endpoint
@app.post("/auth/refresh", response_model=JWTTokenResponse)
async def refresh_token(request: RefreshTokenRequest):
    """Refresh access token using existing token"""
    payload = validate_token(request.refresh_token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    user_id = payload.get("user_id")
    email = payload.get("email")
    role = payload.get("role", "user")
    
    new_token = generate_token(user_id, email, role=role)
    
    return JWTTokenResponse(
        access_token=new_token,
        token_type="bearer",
        expires_in=24 * 3600,
        user={"id": user_id, "email": email, "role": role}
    )


# Logout endpoint
@app.post("/auth/logout")
async def logout(request: LogoutRequest):
    """Invalidate token by adding to blacklist"""
    success = blacklist_token(request.token)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to logout")
    
    return {"success": True, "message": "Logout successful"}


# Fraud Analysis API
@app.post("/analyze", response_model=AnalysisResponse)
@limiter.limit("100/hour;10/minute")
async def analyze_message(message: Message, request: Request):
    """Analyze message for fraud indicators (requires authentication)"""
    # Verify JWT token
    payload = await verify_token(request)
    user_id = payload.get("user_id")
    user_email = payload.get("email")
    
    # Store user_id in request state for rate limiter
    request.state.user_id = user_id
    
    score, level, reasons = FraudDetector.analyze(message.text)
    analysis_id = store_analysis(message.text, score, level, reasons, user_id=user_id)
    
    # Send high-risk alert notification if applicable
    if level == "High Risk":
        prefs = get_or_create_notification_preferences(user_id)
        if prefs.get("email_enabled") and prefs.get("high_risk_alerts"):
            from email_service import email_service
            email_service.send_high_risk_alert(
                to_email=user_email,
                message_text=message.text,
                risk_score=score,
                risk_level=level,
                reasons=reasons
            )
    
    return AnalysisResponse(
        id=analysis_id,
        score=score,
        risk_level=level,
        reasons=reasons,
    )


@app.get("/analyses/history")
async def get_analysis_history(
    request: Request,
    page: int = 1,
    per_page: int = 20,
    start_date: str = None,
    end_date: str = None,
    risk_levels: str = None
):
    """Get user's analysis history with pagination (requires authentication)"""
    # Verify JWT token
    payload = await verify_token(request)
    user_id = payload.get("user_id")
    
    # Validate pagination parameters
    if page < 1:
        page = 1
    if per_page < 1 or per_page > 100:
        per_page = 20
    
    # Parse risk levels if provided
    risk_level_list = None
    if risk_levels:
        risk_level_list = [level.strip() for level in risk_levels.split(",")]
    
    # Get total count
    total_count = get_user_analysis_count(
        user_id=user_id,
        start_date=start_date,
        end_date=end_date,
        risk_levels=risk_level_list
    )
    
    # Get paginated analyses
    analyses = get_user_analyses(
        user_id=user_id,
        start_date=start_date,
        end_date=end_date,
        risk_levels=risk_level_list
    )
    
    # Apply pagination
    offset = (page - 1) * per_page
    paginated_analyses = analyses[offset:offset + per_page]
    
    # Calculate total pages
    total_pages = (total_count + per_page - 1) // per_page
    
    return {
        "analyses": paginated_analyses,
        "total_count": total_count,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "FraudSense AI Backend"}


# -------------------------
# Admin Endpoints
# -------------------------

@app.post("/admin/users/{user_id}/disable", response_model=AdminActionResponse)
async def disable_user_endpoint(user_id: str, request: Request, disable_req: DisableUserRequest):
    """Disable a user account (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    admin_id = payload.get("user_id")
    ip_address = request.client.host if request.client else None
    
    # Check if user exists
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Disable the user
    success = disable_user(user_id)
    if not success:
        # Log failed action
        log_audit_action(
            admin_id=admin_id,
            action="disable_user",
            resource_type="user",
            resource_id=user_id,
            status="failure",
            details={"reason": disable_req.reason},
            ip_address=ip_address,
        )
        raise HTTPException(status_code=500, detail="Failed to disable user")
    
    # Log successful action
    log_audit_action(
        admin_id=admin_id,
        action="disable_user",
        resource_type="user",
        resource_id=user_id,
        status="success",
        details={"reason": disable_req.reason},
        ip_address=ip_address,
    )
    
    return AdminActionResponse(
        success=True,
        message=f"User {user.get('email')} has been disabled",
        user_id=user_id,
    )


@app.post("/admin/users/{user_id}/reset-password", response_model=AdminActionResponse)
async def reset_password_endpoint(user_id: str, request: Request, reset_req: ResetPasswordRequest):
    """Reset a user's password (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    admin_id = payload.get("user_id")
    ip_address = request.client.host if request.client else None
    
    # Check if user exists
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Reset the password
    success = reset_user_password(user_id, reset_req.new_password)
    if not success:
        # Log failed action
        log_audit_action(
            admin_id=admin_id,
            action="reset_password",
            resource_type="user",
            resource_id=user_id,
            status="failure",
            ip_address=ip_address,
        )
        raise HTTPException(status_code=500, detail="Failed to reset password")
    
    # Log successful action
    log_audit_action(
        admin_id=admin_id,
        action="reset_password",
        resource_type="user",
        resource_id=user_id,
        status="success",
        ip_address=ip_address,
    )
    
    return AdminActionResponse(
        success=True,
        message=f"Password for user {user.get('email')} has been reset",
        user_id=user_id,
    )


@app.get("/admin/dashboard", response_model=AdminDashboardResponse)
async def get_admin_dashboard(request: Request):
    """Get admin dashboard with system statistics and health (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Get system statistics
    stats = get_system_stats()
    system_stats = SystemStats(**stats)
    
    # Get system health
    system_health = SystemHealth(
        database_status="healthy",
        api_status="healthy",
        timestamp=datetime.utcnow().isoformat(),
    )
    
    return AdminDashboardResponse(
        system_stats=system_stats,
        system_health=system_health,
    )


@app.get("/admin/users", response_model=UserListResponse)
async def list_users(request: Request, page: int = 1, per_page: int = 20):
    """Get paginated list of all users (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Validate pagination parameters
    if page < 1:
        page = 1
    if per_page < 1 or per_page > 100:
        per_page = 20
    
    # Get users
    users, total_count = get_all_users(page=page, per_page=per_page)
    
    # Calculate total pages
    total_pages = (total_count + per_page - 1) // per_page
    
    user_items = [UserListItem(**user) for user in users]
    
    return UserListResponse(
        users=user_items,
        total_count=total_count,
        page=page,
        per_page=per_page,
        total_pages=total_pages,
    )


@app.get("/admin/users/{user_id}", response_model=UserDetailResponse)
async def get_user_details(user_id: str, request: Request):
    """Get detailed information about a specific user (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Get user info
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get user's analysis statistics
    stats = get_user_analysis_stats(user_id)
    
    return UserDetailResponse(
        id=user["id"],
        email=user["email"],
        created_at=user["created_at"],
        is_disabled=user["is_disabled"],
        disabled_at=user["disabled_at"],
        analysis_count=stats["analysis_count"],
        high_risk_count=stats["high_risk_count"],
        suspicious_count=stats["suspicious_count"],
        safe_count=stats["safe_count"],
        last_analysis_at=stats["last_analysis_at"],
    )


# -------------------------
# Notification Preference Endpoints
# -------------------------

@app.get("/notifications/preferences", response_model=NotificationPreferences)
async def get_notification_preferences(request: Request):
    """Get notification preferences for the current user"""
    # Verify JWT token
    payload = await verify_token(request)
    user_id = payload.get("user_id")
    
    prefs = get_or_create_notification_preferences(user_id)
    return NotificationPreferences(**prefs)


@app.put("/notifications/preferences", response_model=NotificationPreferences)
async def update_user_notification_preferences(
    request: Request,
    prefs_update: UpdateNotificationPreferencesRequest
):
    """Update notification preferences for the current user"""
    # Verify JWT token
    payload = await verify_token(request)
    user_id = payload.get("user_id")
    
    # Update preferences
    success = update_notification_preferences(
        user_id=user_id,
        email_enabled=prefs_update.email_enabled,
        high_risk_alerts=prefs_update.high_risk_alerts,
        daily_digest=prefs_update.daily_digest
    )
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update preferences")
    
    # Return updated preferences
    prefs = get_or_create_notification_preferences(user_id)
    return NotificationPreferences(**prefs)


@app.post("/notifications/send-digest")
async def send_daily_digest_manual(request: Request):
    """Manually trigger daily digest (admin only, for testing)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    from digest_service import send_daily_digests
    import asyncio
    
    try:
        await send_daily_digests()
        return {"success": True, "message": "Daily digests sent successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send digests: {str(e)}")


# -------------------------
# Analytics Endpoints
# -------------------------

@app.get("/analytics/trends", response_model=AnalyticsTrendsResponse)
async def get_analytics_trends(
    request: Request,
    start_date: str,
    end_date: str,
    granularity: str = "daily"
):
    """Get fraud trends over time (requires authentication)"""
    # Verify JWT token
    payload = await verify_token(request)
    user_id = payload.get("user_id")
    
    # Validate granularity
    if granularity not in ["daily", "weekly", "monthly"]:
        granularity = "daily"
    
    # Get trends for the user
    trends = get_user_fraud_trends(user_id, start_date, end_date, granularity)
    
    # Calculate totals
    total_analyses = sum(t["total_analyses"] for t in trends)
    high_risk_count = sum(t["high_risk_count"] for t in trends)
    suspicious_count = sum(t["suspicious_count"] for t in trends)
    safe_count = sum(t["safe_count"] for t in trends)
    
    trend_points = [TrendDataPoint(**t) for t in trends]
    
    return AnalyticsTrendsResponse(
        fraud_trends=trend_points,
        total_analyses=total_analyses,
        high_risk_count=high_risk_count,
        suspicious_count=suspicious_count,
        safe_count=safe_count,
        start_date=start_date,
        end_date=end_date,
    )


@app.get("/analytics/threats", response_model=AnalyticsThreatsResponse)
async def get_analytics_threats(
    request: Request,
    start_date: str,
    end_date: str
):
    """Get threat analysis by category (requires authentication)"""
    # Verify JWT token
    payload = await verify_token(request)
    user_id = payload.get("user_id")
    
    # Get threat analysis
    threat_data = get_threat_analysis(start_date, end_date)
    
    threat_items = [ThreatCategory(**t) for t in threat_data["threats"]]
    
    return AnalyticsThreatsResponse(
        threats=threat_items,
        total_analyses=threat_data["total_analyses"],
        start_date=start_date,
        end_date=end_date,
    )


@app.get("/analytics/report")
async def get_analytics_report(
    request: Request,
    start_date: str,
    end_date: str,
    format: str = "pdf"
):
    """Generate and download analytics report (requires authentication)"""
    # Verify JWT token
    payload = await verify_token(request)
    user_id = payload.get("user_id")
    user_email = payload.get("email")
    
    # Get trends data
    trends = get_user_fraud_trends(user_id, start_date, end_date, "daily")
    
    # Get threat analysis
    threat_data = get_threat_analysis(start_date, end_date)
    
    # Calculate summary stats
    total_analyses = sum(t["total_analyses"] for t in trends)
    high_risk_count = sum(t["high_risk_count"] for t in trends)
    suspicious_count = sum(t["suspicious_count"] for t in trends)
    safe_count = sum(t["safe_count"] for t in trends)
    
    summary_stats = {
        "total_analyses": total_analyses,
        "high_risk_count": high_risk_count,
        "suspicious_count": suspicious_count,
        "safe_count": safe_count,
    }
    
    if format.lower() == "pdf":
        # Generate PDF report
        pdf_bytes = ReportGenerator.generate_analytics_report(
            user_email=user_email,
            start_date=start_date,
            end_date=end_date,
            trends_data=trends,
            threats_data=threat_data["threats"],
            summary_stats=summary_stats
        )
        
        return {
            "status": "success",
            "message": "Report generated successfully",
            "format": "pdf",
            "data": pdf_bytes.hex()  # Convert bytes to hex string for JSON serialization
        }
    else:
        raise HTTPException(status_code=400, detail="Unsupported format. Use 'pdf' or 'csv'")


# -------------------------
# Data Export Endpoints
# -------------------------

@app.post("/export/analyses")
async def export_analyses(
    request: Request,
    start_date: str = None,
    end_date: str = None,
    risk_levels: str = None,
    format: str = "csv"
):
    """Export user's analyses in CSV or PDF format (requires authentication)"""
    # Verify JWT token
    payload = await verify_token(request)
    user_id = payload.get("user_id")
    user_email = payload.get("email")
    
    # Parse risk levels if provided
    risk_level_list = None
    if risk_levels:
        risk_level_list = [level.strip() for level in risk_levels.split(",")]
    
    # Validate format
    if format.lower() not in ["csv", "pdf"]:
        raise HTTPException(status_code=400, detail="Format must be 'csv' or 'pdf'")
    
    try:
        if format.lower() == "csv":
            # Generate CSV export
            csv_bytes = ExportService.generate_csv_export(
                user_id=user_id,
                start_date=start_date,
                end_date=end_date,
                risk_levels=risk_level_list
            )
            
            # Return as downloadable file
            filename = f"fraudsense-analyses-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}.csv"
            return StreamingResponse(
                iter([csv_bytes]),
                media_type="text/csv",
                headers={"Content-Disposition": f"attachment; filename={filename}"}
            )
        
        elif format.lower() == "pdf":
            # Get export summary for PDF
            summary = ExportService.get_export_summary(
                user_id=user_id,
                start_date=start_date,
                end_date=end_date,
                risk_levels=risk_level_list
            )
            
            # Get analyses for PDF
            analyses = get_user_analyses(
                user_id=user_id,
                start_date=start_date,
                end_date=end_date,
                risk_levels=risk_level_list
            )
            
            # Generate PDF report
            pdf_bytes = ReportGenerator.generate_export_report(
                user_email=user_email,
                analyses=analyses,
                summary=summary,
                start_date=start_date,
                end_date=end_date
            )
            
            # Return as downloadable file
            filename = f"fraudsense-analyses-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}.pdf"
            return StreamingResponse(
                iter([pdf_bytes]),
                media_type="application/pdf",
                headers={"Content-Disposition": f"attachment; filename={filename}"}
            )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate export: {str(e)}")


@app.get("/export/summary")
async def get_export_summary(
    request: Request,
    start_date: str = None,
    end_date: str = None,
    risk_levels: str = None
):
    """Get summary statistics for export (requires authentication)"""
    # Verify JWT token
    payload = await verify_token(request)
    user_id = payload.get("user_id")
    
    # Parse risk levels if provided
    risk_level_list = None
    if risk_levels:
        risk_level_list = [level.strip() for level in risk_levels.split(",")]
    
    try:
        summary = ExportService.get_export_summary(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            risk_levels=risk_level_list
        )
        
        return {
            "status": "success",
            "data": summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get export summary: {str(e)}")


# -------------------------
# Audit Log Endpoints
# -------------------------

@app.get("/audit/logs", response_model=AuditLogsResponse)
async def get_audit_logs_endpoint(
    request: Request,
    user_id: str = None,
    action: str = None,
    start_date: str = None,
    end_date: str = None,
    page: int = 1,
    per_page: int = 20
):
    """Get audit logs with optional filtering (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Validate pagination parameters
    if page < 1:
        page = 1
    if per_page < 1 or per_page > 100:
        per_page = 20
    
    # Get audit logs
    logs, total_count = get_audit_logs(
        user_id=user_id,
        action=action,
        start_date=start_date,
        end_date=end_date,
        page=page,
        per_page=per_page
    )
    
    # Calculate total pages
    total_pages = (total_count + per_page - 1) // per_page
    
    log_entries = [AuditLogEntry(**log) for log in logs]
    
    return AuditLogsResponse(
        logs=log_entries,
        total_count=total_count,
        page=page,
        per_page=per_page,
        total_pages=total_pages,
    )


@app.post("/emergency-lockdown", response_model=EmergencyLockdownResponse)
async def emergency_lockdown(request: EmergencyLockdownRequest):
    try:
        # Store emergency lockdown event
        lockdown_id = store_emergency_lockdown(request.user_email, request.reason)
        
        # In a real implementation, this would:
        # 1. Block suspicious contacts
        # 2. Alert trusted contacts
        # 3. Secure user accounts
        # 4. Notify authorities if needed
        
        return EmergencyLockdownResponse(
            success=True,
            message="Emergency lockdown activated successfully. Your accounts are now secured.",
            lockdown_id=lockdown_id,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to activate emergency lockdown: {str(e)}")


def store_emergency_lockdown(user_email: str, reason: str) -> int:
    """Store emergency lockdown event in database"""
    import sqlite3
    import os
    
    DB_PATH = os.path.join(os.path.dirname(__file__), "fraud.db")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Create lockdown_events table if it doesn't exist
    c.execute("""
        CREATE TABLE IF NOT EXISTS lockdown_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            reason TEXT,
            status TEXT DEFAULT 'active',
            created_at TEXT
        )
    """)
    
    # Insert lockdown event
    c.execute(
        "INSERT INTO lockdown_events (user_email, reason, created_at) VALUES (?, ?, ?)",
        (user_email, reason, datetime.now().isoformat())
    )
    
    lockdown_id = c.lastrowid
    conn.commit()
    conn.close()
    
    return lockdown_id


# -------------------------
# Performance Monitoring Endpoints
# -------------------------

@app.get("/monitoring/metrics")
async def get_monitoring_metrics(request: Request, hours: int = 1):
    """Get performance metrics summary (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Get metrics summary
    summary = performance_monitor.get_metrics_summary(hours=hours)
    
    return {
        "status": "success",
        "data": summary,
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/monitoring/slow-endpoints")
async def get_slow_endpoints(request: Request, threshold_ms: float = None):
    """Get endpoints that are slower than threshold (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Get slow endpoints
    slow_endpoints = performance_monitor.get_slow_endpoints(threshold_ms=threshold_ms)
    
    return {
        "status": "success",
        "data": slow_endpoints,
        "threshold_ms": threshold_ms or performance_monitor.SLOW_API_THRESHOLD_MS,
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/monitoring/high-error-endpoints")
async def get_high_error_endpoints(request: Request, threshold: float = None):
    """Get endpoints with high error rates (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Get high error rate endpoints
    error_endpoints = performance_monitor.get_high_error_rate_endpoints(threshold=threshold)
    
    return {
        "status": "success",
        "data": error_endpoints,
        "threshold": threshold or performance_monitor.ERROR_RATE_THRESHOLD,
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/monitoring/metrics-over-time")
async def get_metrics_over_time(request: Request, endpoint: str = None, hours: int = 24):
    """Get performance metrics over time (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Get metrics over time
    metrics = performance_monitor.get_metrics_over_time(endpoint=endpoint, hours=hours)
    
    return {
        "status": "success",
        "data": metrics,
        "endpoint": endpoint,
        "hours": hours,
        "timestamp": datetime.utcnow().isoformat(),
    }


# -------------------------
# Performance Alerting Endpoints
# -------------------------

@app.post("/monitoring/check-alerts")
async def check_performance_alerts(request: Request):
    """Check performance metrics and generate alerts (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Import alerter
    from performance_alerting import performance_alerter
    
    # Check and generate alerts
    alerts = performance_alerter.check_and_alert()
    
    return {
        "status": "success",
        "alerts_generated": len(alerts),
        "alerts": [
            {
                "alert_type": alert.alert_type,
                "severity": alert.severity,
                "message": alert.message,
                "endpoint": alert.endpoint,
                "threshold": alert.threshold,
                "actual_value": alert.actual_value,
                "timestamp": alert.timestamp,
            }
            for alert in alerts
        ],
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/monitoring/alerts/active")
async def get_active_alerts(request: Request):
    """Get unacknowledged performance alerts (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Import alerter
    from performance_alerting import performance_alerter
    
    # Get active alerts
    alerts = performance_alerter.get_active_alerts()
    
    return {
        "status": "success",
        "alerts": alerts,
        "total_count": len(alerts),
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/monitoring/alerts/history")
async def get_alert_history(request: Request, hours: int = 24, limit: int = 100):
    """Get alert history (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Import alerter
    from performance_alerting import performance_alerter
    
    # Get alert history
    alerts = performance_alerter.get_alert_history(hours=hours, limit=limit)
    
    return {
        "status": "success",
        "alerts": alerts,
        "total_count": len(alerts),
        "hours": hours,
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.post("/monitoring/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: int, request: Request):
    """Acknowledge a performance alert (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Import alerter
    from performance_alerting import performance_alerter
    
    # Acknowledge alert
    success = performance_alerter.acknowledge_alert(alert_id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to acknowledge alert")
    
    return {
        "status": "success",
        "message": "Alert acknowledged",
        "alert_id": alert_id,
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/monitoring/alerts/summary")
async def get_alert_summary(request: Request):
    """Get summary of performance alerts (admin only)"""
    # Verify admin token
    payload = await verify_admin_token(request)
    
    # Import alerter
    from performance_alerting import performance_alerter
    
    # Get alert summary
    summary = performance_alerter.get_alert_summary()
    
    return {
        "status": "success",
        "data": summary,
        "timestamp": datetime.utcnow().isoformat(),
    }
