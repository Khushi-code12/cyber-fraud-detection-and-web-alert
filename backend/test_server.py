#!/usr/bin/env python3
"""
Minimal test server to verify backend connectivity
"""
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import uvicorn

app = FastAPI(title="FraudSense AI Test Server")

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "FraudSense AI Backend is running"}

@app.get("/health")
def health():
    return {"status": "ok", "service": "FraudSense AI Backend"}

@app.post("/signup")
def signup(data: dict):
    return {"success": True, "message": "Signup successful"}

@app.post("/login")
def login(data: dict):
    return {
        "access_token": "test_token_12345",
        "token_type": "bearer",
        "expires_in": 86400,
        "user": {"id": "user-123", "email": data.get("email", "test@example.com"), "role": "user"}
    }

@app.post("/analyze")
def analyze(data: dict):
    text = data.get("text", "").lower()
    score = 0
    reasons = []
    
    if "won" in text or "prize" in text or "reward" in text:
        score += 25
        reasons.append("Fake reward or lottery pattern")
    
    if "urgent" in text or "immediately" in text or "act now" in text:
        score += 20
        reasons.append("Urgency-based language detected")
    
    if "http" in text or "www" in text or "click" in text:
        score += 15
        reasons.append("Suspicious link detected")
    
    if "otp" in text or "bank" in text or "account" in text:
        score += 20
        reasons.append("Sensitive information request")
    
    if score > 100:
        score = 100
    
    if score <= 30:
        level = "Safe"
    elif score <= 60:
        level = "Suspicious"
    else:
        level = "High Risk"
    
    return {
        "id": 1,
        "score": score,
        "risk_level": level,
        "reasons": reasons
    }

# Notification endpoints
@app.get("/notifications/preferences")
def get_notification_preferences():
    return {
        "user_id": "user-123",
        "email_enabled": True,
        "high_risk_alerts": True,
        "daily_digest": False
    }

@app.put("/notifications/preferences")
def update_notification_preferences(data: dict):
    return {
        "user_id": "user-123",
        "email_enabled": data.get("email_enabled", True),
        "high_risk_alerts": data.get("high_risk_alerts", True),
        "daily_digest": data.get("daily_digest", False)
    }

# Analytics endpoints
@app.get("/analytics/trends")
def get_analytics_trends(start_date: Optional[str] = Query(None), end_date: Optional[str] = Query(None), granularity: str = Query("daily")):
    return {
        "fraud_trends": [
            {"date": "2024-01-01", "total_analyses": 10, "high_risk_count": 2, "suspicious_count": 3, "safe_count": 5},
            {"date": "2024-01-02", "total_analyses": 15, "high_risk_count": 3, "suspicious_count": 5, "safe_count": 7},
        ],
        "total_analyses": 25,
        "high_risk_count": 5,
        "suspicious_count": 8,
        "safe_count": 12,
        "start_date": start_date,
        "end_date": end_date
    }

@app.get("/analytics/threats")
def get_analytics_threats(start_date: Optional[str] = Query(None), end_date: Optional[str] = Query(None)):
    return {
        "threats": [
            {"category": "Phishing", "count": 15, "percentage": 35.0, "trend": "up"},
            {"category": "Lottery Scam", "count": 12, "percentage": 28.0, "trend": "stable"},
            {"category": "Investment Fraud", "count": 10, "percentage": 23.0, "trend": "down"},
            {"category": "Romance Scam", "count": 6, "percentage": 14.0, "trend": "up"},
        ],
        "total_analyses": 43,
        "start_date": start_date,
        "end_date": end_date
    }

# Export endpoints
@app.get("/export/summary")
def get_export_summary(start_date: Optional[str] = Query(None), end_date: Optional[str] = Query(None), risk_levels: Optional[str] = Query(None)):
    return {
        "status": "success",
        "data": {
            "total_analyses": 25,
            "high_risk_count": 5,
            "suspicious_count": 8,
            "safe_count": 12,
            "date_range": f"{start_date} to {end_date}",
            "risk_levels": risk_levels or "all"
        }
    }

@app.post("/export/analyses")
def export_analyses(format: Optional[str] = Query("csv"), start_date: Optional[str] = Query(None), end_date: Optional[str] = Query(None), risk_levels: Optional[str] = Query(None)):
    if format and format.lower() == "csv":
        csv_content = "id,text,score,risk_level,timestamp\n1,Test message,75,High Risk,2024-01-01T10:00:00\n2,Safe message,20,Safe,2024-01-01T11:00:00"
        return {"status": "success", "format": "csv", "data": csv_content}
    else:
        return {"status": "success", "format": "pdf", "data": "PDF report generated"}

# Admin endpoints
@app.get("/admin/dashboard")
def get_admin_dashboard():
    return {
        "system_stats": {
            "total_users": 5,
            "total_analyses": 43,
            "fraud_detection_rate": 65.1,
            "high_risk_count": 5,
            "suspicious_count": 8,
            "safe_count": 12
        },
        "system_health": {
            "database_status": "healthy",
            "api_status": "healthy",
            "timestamp": "2024-01-01T12:00:00"
        }
    }

@app.get("/admin/users")
def get_admin_users(page: int = Query(1), per_page: int = Query(20)):
    return {
        "users": [
            {"id": "user-1", "email": "user1@example.com", "created_at": "2024-01-01", "is_disabled": False, "analysis_count": 10},
            {"id": "user-2", "email": "user2@example.com", "created_at": "2024-01-02", "is_disabled": False, "analysis_count": 15},
            {"id": "user-3", "email": "user3@example.com", "created_at": "2024-01-03", "is_disabled": False, "analysis_count": 18},
        ],
        "total_count": 3,
        "page": page,
        "per_page": per_page,
        "total_pages": 1
    }

@app.get("/admin/users/{user_id}")
def get_user_details(user_id: str):
    return {
        "id": user_id,
        "email": f"user@example.com",
        "created_at": "2024-01-01",
        "is_disabled": False,
        "disabled_at": None,
        "analysis_count": 10,
        "high_risk_count": 2,
        "suspicious_count": 3,
        "safe_count": 5,
        "last_analysis_at": "2024-01-01T12:00:00"
    }

@app.post("/admin/users/{user_id}/disable")
def disable_user(user_id: str, data: dict):
    return {
        "success": True,
        "message": f"User {user_id} has been disabled",
        "user_id": user_id
    }

# Audit logs endpoint
@app.get("/audit/logs")
def get_audit_logs(page: int = Query(1), per_page: int = Query(20)):
    return {
        "logs": [
            {"id": 1, "admin_id": "admin-1", "action": "disable_user", "resource_type": "user", "resource_id": "user-1", "timestamp": "2024-01-01T10:00:00", "ip_address": "192.168.1.1", "status": "success", "details": None},
            {"id": 2, "admin_id": "admin-1", "action": "reset_password", "resource_type": "user", "resource_id": "user-2", "timestamp": "2024-01-01T11:00:00", "ip_address": "192.168.1.1", "status": "success", "details": None},
        ],
        "total_count": 2,
        "page": page,
        "per_page": per_page,
        "total_pages": 1
    }

# Performance monitoring endpoint
@app.get("/monitoring/metrics")
def get_monitoring_metrics(hours: int = Query(1)):
    return {
        "metrics": [
            {"timestamp": "2024-01-01T12:00:00", "page_load_time_ms": 250, "api_response_time_ms": 150, "error_rate": 0.5},
            {"timestamp": "2024-01-01T12:05:00", "page_load_time_ms": 280, "api_response_time_ms": 160, "error_rate": 0.3},
        ],
        "summary": {
            "avg_page_load_time_ms": 265,
            "avg_api_response_time_ms": 155,
            "avg_error_rate": 0.4,
            "total_requests": 1000
        }
    }

# Analysis history endpoint
@app.get("/analyses/history")
def get_analysis_history(page: int = Query(1), per_page: int = Query(20)):
    return {
        "analyses": [
            {"id": 1, "text": "You won a prize!", "score": 75, "risk_level": "High Risk", "timestamp": "2024-01-01T10:00:00", "reasons": ["Fake reward"]},
            {"id": 2, "text": "Hello there", "score": 10, "risk_level": "Safe", "timestamp": "2024-01-01T11:00:00", "reasons": []},
        ],
        "total_count": 2,
        "page": page,
        "per_page": per_page,
        "total_pages": 1
    }

if __name__ == "__main__":
    print("Starting FraudSense AI Test Server...")
    print("Server will run on http://localhost:8000")
    print("Press Ctrl+C to stop")
    uvicorn.run(app, host="0.0.0.0", port=8000)
