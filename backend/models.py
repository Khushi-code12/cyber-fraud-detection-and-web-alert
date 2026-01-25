"""
API request/response models for FraudSense
"""
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional


class User(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=6, description="Password (min 6 chars)")


class Message(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000, description="Text to analyze")


class AnalysisResponse(BaseModel):
    id: int = Field(..., description="Analysis record ID")
    score: int = Field(..., ge=0, le=100, description="Fraud risk score 0-100")
    risk_level: str = Field(..., description="Risk level: Safe, Suspicious, or High Risk")
    reasons: List[str] = Field(..., description="List of detected fraud indicators")


class AuthResponse(BaseModel):
    success: bool
    message: str


class JWTTokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")
    user: dict = Field(..., description="User information")


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., description="Refresh token for obtaining new access token")


class LogoutRequest(BaseModel):
    token: str = Field(..., description="Token to invalidate")


class DisableUserRequest(BaseModel):
    reason: str = Field(..., description="Reason for disabling the user")


class ResetPasswordRequest(BaseModel):
    new_password: str = Field(..., min_length=6, description="New password (min 6 chars)")


class UserInfo(BaseModel):
    id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    created_at: str = Field(..., description="Account creation timestamp")
    is_disabled: bool = Field(..., description="Whether user is disabled")
    disabled_at: str = Field(None, description="Timestamp when user was disabled")


class AdminActionResponse(BaseModel):
    success: bool = Field(..., description="Whether action succeeded")
    message: str = Field(..., description="Response message")
    user_id: str = Field(..., description="User ID that was acted upon")


class SystemStats(BaseModel):
    total_users: int = Field(..., description="Total number of users")
    total_analyses: int = Field(..., description="Total number of analyses performed")
    fraud_detection_rate: float = Field(..., description="Percentage of analyses flagged as fraud")
    high_risk_count: int = Field(..., description="Number of high-risk analyses")
    suspicious_count: int = Field(..., description="Number of suspicious analyses")
    safe_count: int = Field(..., description="Number of safe analyses")


class SystemHealth(BaseModel):
    database_status: str = Field(..., description="Database connection status")
    api_status: str = Field(..., description="API service status")
    timestamp: str = Field(..., description="Health check timestamp")


class AdminDashboardResponse(BaseModel):
    system_stats: SystemStats = Field(..., description="System statistics")
    system_health: SystemHealth = Field(..., description="System health status")


class UserListItem(BaseModel):
    id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    created_at: str = Field(..., description="Account creation timestamp")
    is_disabled: bool = Field(..., description="Whether user is disabled")
    analysis_count: int = Field(..., description="Number of analyses by this user")


class UserListResponse(BaseModel):
    users: List[UserListItem] = Field(..., description="List of users")
    total_count: int = Field(..., description="Total number of users")
    page: int = Field(..., description="Current page number")
    per_page: int = Field(..., description="Items per page")
    total_pages: int = Field(..., description="Total number of pages")


class UserDetailResponse(BaseModel):
    id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    created_at: str = Field(..., description="Account creation timestamp")
    is_disabled: bool = Field(..., description="Whether user is disabled")
    disabled_at: Optional[str] = Field(None, description="Timestamp when user was disabled")
    analysis_count: int = Field(..., description="Total analyses by user")
    high_risk_count: int = Field(..., description="High-risk analyses by user")
    suspicious_count: int = Field(..., description="Suspicious analyses by user")
    safe_count: int = Field(..., description="Safe analyses by user")
    last_analysis_at: Optional[str] = Field(None, description="Timestamp of last analysis")


class NotificationPreferences(BaseModel):
    user_id: str = Field(..., description="User ID")
    email_enabled: bool = Field(..., description="Whether email notifications are enabled")
    high_risk_alerts: bool = Field(..., description="Whether high-risk alerts are enabled")
    daily_digest: bool = Field(..., description="Whether daily digest is enabled")


class UpdateNotificationPreferencesRequest(BaseModel):
    email_enabled: Optional[bool] = Field(None, description="Whether email notifications are enabled")
    high_risk_alerts: Optional[bool] = Field(None, description="Whether high-risk alerts are enabled")
    daily_digest: Optional[bool] = Field(None, description="Whether daily digest is enabled")


# Analytics Models

class TrendDataPoint(BaseModel):
    date: str = Field(..., description="Date in YYYY-MM-DD format")
    total_analyses: int = Field(..., description="Total analyses on this date")
    high_risk_count: int = Field(..., description="High-risk analyses on this date")
    suspicious_count: int = Field(..., description="Suspicious analyses on this date")
    safe_count: int = Field(..., description="Safe analyses on this date")


class AnalyticsTrendsResponse(BaseModel):
    fraud_trends: List[TrendDataPoint] = Field(..., description="Fraud trends over time")
    total_analyses: int = Field(..., description="Total analyses in period")
    high_risk_count: int = Field(..., description="Total high-risk analyses in period")
    suspicious_count: int = Field(..., description="Total suspicious analyses in period")
    safe_count: int = Field(..., description="Total safe analyses in period")
    start_date: str = Field(..., description="Start date of analysis period")
    end_date: str = Field(..., description="End date of analysis period")


class ThreatCategory(BaseModel):
    category: str = Field(..., description="Threat category name")
    count: int = Field(..., description="Number of occurrences")
    percentage: float = Field(..., description="Percentage of total analyses")
    trend: str = Field(..., description="Trend direction: up, down, or stable")


class AnalyticsThreatsResponse(BaseModel):
    threats: List[ThreatCategory] = Field(..., description="List of threat categories")
    total_analyses: int = Field(..., description="Total analyses in period")
    start_date: str = Field(..., description="Start date of analysis period")
    end_date: str = Field(..., description="End date of analysis period")


class AuditLogEntry(BaseModel):
    id: int = Field(..., description="Audit log entry ID")
    admin_id: str = Field(..., description="Admin user ID who performed the action")
    action: str = Field(..., description="Action performed (e.g., disable_user, reset_password)")
    resource_type: str = Field(..., description="Type of resource affected (e.g., user, system)")
    resource_id: str = Field(..., description="ID of the resource affected")
    timestamp: str = Field(..., description="Timestamp of the action")
    ip_address: Optional[str] = Field(None, description="IP address of the admin")
    status: str = Field(..., description="Status of the action (success or failure)")
    details: Optional[dict] = Field(None, description="Additional details about the action")


class AuditLogsResponse(BaseModel):
    logs: List[AuditLogEntry] = Field(..., description="List of audit log entries")
    total_count: int = Field(..., description="Total number of audit logs")
    page: int = Field(..., description="Current page number")
    per_page: int = Field(..., description="Items per page")
    total_pages: int = Field(..., description="Total number of pages")
