"""
Audit logging middleware for tracking all API actions
"""
from fastapi import Request
from datetime import datetime
from database import log_audit_action
import json


class AuditLoggingMiddleware:
    """Middleware to log all API actions for audit purposes"""
    
    # Endpoints that should be logged
    AUDIT_ENDPOINTS = {
        "/admin/users": ["GET", "POST"],
        "/admin/users/{user_id}": ["GET"],
        "/admin/users/{user_id}/disable": ["POST"],
        "/admin/users/{user_id}/reset-password": ["POST"],
        "/admin/dashboard": ["GET"],
        "/analyze": ["POST"],
        "/notifications/preferences": ["GET", "PUT"],
        "/export/analyses": ["POST"],
        "/auth/logout": ["POST"],
    }
    
    @staticmethod
    def should_audit(path: str, method: str) -> bool:
        """Check if endpoint should be audited"""
        for endpoint_pattern, methods in AuditLoggingMiddleware.AUDIT_ENDPOINTS.items():
            if method in methods:
                # Check if path matches pattern
                if AuditLoggingMiddleware.path_matches(path, endpoint_pattern):
                    return True
        return False
    
    @staticmethod
    def path_matches(path: str, pattern: str) -> bool:
        """Check if path matches pattern (handles {param} style patterns)"""
        path_parts = path.split("/")
        pattern_parts = pattern.split("/")
        
        if len(path_parts) != len(pattern_parts):
            return False
        
        for path_part, pattern_part in zip(path_parts, pattern_parts):
            if pattern_part.startswith("{") and pattern_part.endswith("}"):
                # This is a parameter, matches anything
                continue
            elif path_part != pattern_part:
                return False
        
        return True
    
    @staticmethod
    def extract_resource_info(path: str, method: str, body: dict = None) -> tuple:
        """Extract resource type and ID from request"""
        path_parts = path.split("/")
        
        if "admin" in path:
            if "users" in path:
                resource_type = "user"
                # Try to extract user ID from path
                try:
                    user_id_index = path_parts.index("users") + 1
                    if user_id_index < len(path_parts):
                        resource_id = path_parts[user_id_index]
                    else:
                        resource_id = "unknown"
                except (ValueError, IndexError):
                    resource_id = "unknown"
            elif "dashboard" in path:
                resource_type = "system"
                resource_id = "dashboard"
            else:
                resource_type = "admin"
                resource_id = "unknown"
        elif "analyze" in path:
            resource_type = "analysis"
            resource_id = "new"
        elif "notifications" in path:
            resource_type = "notification_preferences"
            resource_id = "user_preferences"
        elif "export" in path:
            resource_type = "export"
            resource_id = "analyses"
        elif "auth" in path:
            resource_type = "auth"
            resource_id = "session"
        else:
            resource_type = "unknown"
            resource_id = "unknown"
        
        return resource_type, resource_id
    
    @staticmethod
    def extract_action(path: str, method: str) -> str:
        """Extract action name from request"""
        path_lower = path.lower()
        
        if "disable" in path_lower:
            return "disable_user"
        elif "reset-password" in path_lower:
            return "reset_password"
        elif "dashboard" in path_lower:
            return "view_dashboard"
        elif "analyze" in path_lower:
            return "analyze_message"
        elif "export" in path_lower:
            return "export_analyses"
        elif "preferences" in path_lower:
            if method == "GET":
                return "view_notification_preferences"
            elif method == "PUT":
                return "update_notification_preferences"
        elif "logout" in path_lower:
            return "logout"
        elif "users" in path_lower:
            if method == "GET":
                return "view_users" if path.count("/") == 2 else "view_user_details"
            elif method == "POST":
                return "create_user"
        
        return f"{method.lower()}_request"


async def log_request_action(
    request: Request,
    user_id: str,
    status_code: int,
    response_body: dict = None
):
    """
    Log an API request action to audit log
    
    Args:
        request: FastAPI Request object
        user_id: The user ID performing the action
        status_code: HTTP status code of response
        response_body: Response body (optional)
    """
    try:
        path = request.url.path
        method = request.method
        
        # Check if this endpoint should be audited
        if not AuditLoggingMiddleware.should_audit(path, method):
            return
        
        # Extract resource info
        resource_type, resource_id = AuditLoggingMiddleware.extract_resource_info(path, method)
        
        # Extract action
        action = AuditLoggingMiddleware.extract_action(path, method)
        
        # Determine status
        status = "success" if 200 <= status_code < 300 else "failure"
        
        # Get IP address
        ip_address = request.client.host if request.client else None
        
        # Build details
        details = {
            "method": method,
            "path": path,
            "status_code": status_code,
        }
        
        # Log the action
        log_audit_action(
            admin_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            status=status,
            details=details,
            ip_address=ip_address,
        )
    except Exception as e:
        # Don't fail the request if logging fails
        print(f"Error logging audit action: {str(e)}")
