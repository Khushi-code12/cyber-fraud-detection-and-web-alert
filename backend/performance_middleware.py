"""
Performance Monitoring Middleware

Tracks API response times and collects performance metrics for all endpoints.
"""

import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from datetime import datetime
from performance_monitor import performance_monitor, PerformanceMetrics


class PerformanceMonitoringMiddleware(BaseHTTPMiddleware):
    """Middleware to track performance metrics for all requests"""
    
    async def dispatch(self, request: Request, call_next) -> Response:
        """Track request performance"""
        # Record start time
        start_time = time.time()
        
        # Extract user_id if available from request state
        user_id = getattr(request.state, "user_id", None)
        
        # Call the next middleware/endpoint
        try:
            response = await call_next(request)
            error = False
        except Exception as e:
            # Record error metric
            error = True
            raise
        finally:
            # Calculate response time in milliseconds
            end_time = time.time()
            response_time_ms = (end_time - start_time) * 1000
            
            # Create metric
            metric = PerformanceMetrics()
            metric.endpoint = request.url.path
            metric.method = request.method
            metric.response_time = response_time_ms
            metric.status_code = response.status_code if not error else 500
            metric.timestamp = datetime.utcnow().isoformat()
            metric.user_id = user_id
            metric.error = error
            
            # Record metric
            performance_monitor.record_metric(metric)
        
        return response
