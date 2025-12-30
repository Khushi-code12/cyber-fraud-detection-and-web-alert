"""
Rate limiting middleware for API endpoints
Tracks requests by user ID and IP address
"""
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request, HTTPException, status
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize limiter with custom key function
def get_rate_limit_key(request: Request) -> str:
    """
    Generate rate limit key based on user ID or IP address
    Prioritizes user ID if available (from JWT token)
    Falls back to IP address for unauthenticated requests
    """
    # Try to get user_id from request state (set by auth middleware)
    if hasattr(request.state, "user_id"):
        return f"user:{request.state.user_id}"
    
    # Fall back to IP address
    ip = get_remote_address(request)
    return f"ip:{ip}"


# Create limiter instance
limiter = Limiter(key_func=get_rate_limit_key)


class RateLimitConfig:
    """Configuration for rate limiting"""
    # 100 requests per hour per user
    REQUESTS_PER_HOUR = 100
    # 10 requests per minute per user
    REQUESTS_PER_MINUTE = 10
    
    # Rate limit strings for slowapi
    HOUR_LIMIT = f"{REQUESTS_PER_HOUR}/hour"
    MINUTE_LIMIT = f"{REQUESTS_PER_MINUTE}/minute"


def log_rate_limit_violation(request: Request, key: str) -> None:
    """
    Log rate limit violations for audit purposes
    Logs to both application logger and database
    
    Args:
        request: FastAPI request object
        key: Rate limit key (user_id or IP)
    """
    from database import log_rate_limit_violation as db_log_violation
    
    timestamp = datetime.now().isoformat()
    endpoint = request.url.path
    method = request.method
    ip_address = get_remote_address(request)
    
    # Log to application logger
    logger.warning(
        f"RATE_LIMIT_VIOLATION | timestamp={timestamp} | key={key} | "
        f"endpoint={endpoint} | method={method} | ip={ip_address}"
    )
    
    # Log to database for audit trail
    db_log_violation(key, endpoint, method, ip_address)


def rate_limit_error_handler(request: Request, exc: RateLimitExceeded) -> HTTPException:
    """
    Custom error handler for rate limit exceeded
    Returns 429 with appropriate headers
    """
    key = get_rate_limit_key(request)
    log_rate_limit_violation(request, key)
    
    # Calculate retry-after time (in seconds)
    # For simplicity, use 60 seconds
    retry_after = 60
    
    raise HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail="Rate limit exceeded. Too many requests.",
        headers={
            "Retry-After": str(retry_after),
            "X-RateLimit-Remaining": "0",
        }
    )
