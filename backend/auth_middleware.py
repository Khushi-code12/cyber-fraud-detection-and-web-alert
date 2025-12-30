"""
Authentication middleware for JWT validation
"""
from fastapi import Request, HTTPException, status
from jwt_utils import validate_token, extract_token_from_header
from database import is_token_blacklisted
from typing import Optional, Dict, Any


async def verify_token(request: Request) -> Dict[str, Any]:
    """
    Verify JWT token from request headers
    
    Args:
        request: FastAPI request object
    
    Returns:
        Token payload if valid
    
    Raises:
        HTTPException: If token is missing, invalid, or expired
    """
    auth_header = request.headers.get("Authorization")
    token = extract_token_from_header(auth_header)
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if token is blacklisted
    if is_token_blacklisted(token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been invalidated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    payload = validate_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return payload


async def verify_admin_token(request: Request) -> Dict[str, Any]:
    """
    Verify JWT token and ensure user has admin role
    
    Args:
        request: FastAPI request object
    
    Returns:
        Token payload if valid and user is admin
    
    Raises:
        HTTPException: If token is invalid or user is not admin
    """
    payload = await verify_token(request)
    
    if payload.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    
    return payload
