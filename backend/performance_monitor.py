"""
Performance Monitoring Module

Tracks API response times, page load times, and other performance metrics.
Stores metrics for analysis and alerting.
"""

import time
import sqlite3
import os
from datetime import datetime
from typing import Dict, List, Optional
from collections import defaultdict


class PerformanceMetrics:
    """Data class for performance metrics"""
    
    def __init__(self):
        self.endpoint: str = ""
        self.method: str = ""
        self.response_time: float = 0.0  # in milliseconds
        self.status_code: int = 0
        self.timestamp: str = ""
        self.user_id: Optional[str] = None
        self.error: bool = False


class PerformanceMonitor:
    """Monitors and stores performance metrics"""
    
    DB_PATH = os.path.join(os.path.dirname(__file__), "fraud.db")
    
    # Thresholds for alerting
    SLOW_QUERY_THRESHOLD_MS = 100  # 100ms
    SLOW_API_THRESHOLD_MS = 500    # 500ms
    ERROR_RATE_THRESHOLD = 0.05    # 5%
    
    def __init__(self):
        self.metrics_buffer: List[PerformanceMetrics] = []
        self.endpoint_stats: Dict[str, Dict] = defaultdict(lambda: {
            "total_requests": 0,
            "total_time": 0.0,
            "error_count": 0,
            "min_time": float('inf'),
            "max_time": 0.0,
        })
        self._init_db()
    
    def _init_db(self):
        """Initialize performance metrics table"""
        conn = sqlite3.connect(self.DB_PATH)
        c = conn.cursor()
        
        c.execute("""
            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                endpoint TEXT NOT NULL,
                method TEXT NOT NULL,
                response_time_ms REAL NOT NULL,
                status_code INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                user_id TEXT,
                error BOOLEAN DEFAULT 0
            )
        """)
        
        # Create index for efficient querying
        c.execute("""
            CREATE INDEX IF NOT EXISTS idx_performance_timestamp 
            ON performance_metrics(timestamp)
        """)
        
        c.execute("""
            CREATE INDEX IF NOT EXISTS idx_performance_endpoint 
            ON performance_metrics(endpoint)
        """)
        
        conn.commit()
        conn.close()
    
    def record_metric(self, metric: PerformanceMetrics) -> None:
        """Record a performance metric"""
        # Store in buffer
        self.metrics_buffer.append(metric)
        
        # Update endpoint statistics
        endpoint_key = f"{metric.method} {metric.endpoint}"
        stats = self.endpoint_stats[endpoint_key]
        stats["total_requests"] += 1
        stats["total_time"] += metric.response_time
        stats["min_time"] = min(stats["min_time"], metric.response_time)
        stats["max_time"] = max(stats["max_time"], metric.response_time)
        
        if metric.error or metric.status_code >= 400:
            stats["error_count"] += 1
        
        # Persist to database
        self._persist_metric(metric)
    
    def _persist_metric(self, metric: PerformanceMetrics) -> None:
        """Persist metric to database"""
        try:
            conn = sqlite3.connect(self.DB_PATH)
            c = conn.cursor()
            
            c.execute("""
                INSERT INTO performance_metrics 
                (endpoint, method, response_time_ms, status_code, timestamp, user_id, error)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                metric.endpoint,
                metric.method,
                metric.response_time,
                metric.status_code,
                metric.timestamp,
                metric.user_id,
                1 if metric.error else 0
            ))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error persisting metric: {e}")
    
    def get_metrics_summary(self, hours: int = 1) -> Dict:
        """Get summary of metrics for the last N hours"""
        try:
            conn = sqlite3.connect(self.DB_PATH)
            c = conn.cursor()
            
            # Get metrics from last N hours
            c.execute("""
                SELECT 
                    endpoint,
                    method,
                    COUNT(*) as request_count,
                    AVG(response_time_ms) as avg_response_time,
                    MIN(response_time_ms) as min_response_time,
                    MAX(response_time_ms) as max_response_time,
                    SUM(CASE WHEN error = 1 THEN 1 ELSE 0 END) as error_count
                FROM performance_metrics
                WHERE timestamp > datetime('now', '-' || ? || ' hours')
                GROUP BY endpoint, method
                ORDER BY avg_response_time DESC
            """, (hours,))
            
            rows = c.fetchall()
            conn.close()
            
            endpoints = []
            for row in rows:
                endpoints.append({
                    "endpoint": row[0],
                    "method": row[1],
                    "request_count": row[2],
                    "avg_response_time_ms": round(row[3], 2),
                    "min_response_time_ms": round(row[4], 2),
                    "max_response_time_ms": round(row[5], 2),
                    "error_count": row[6],
                    "error_rate": round(row[6] / row[2], 4) if row[2] > 0 else 0,
                })
            
            # Calculate overall stats
            total_requests = sum(e["request_count"] for e in endpoints)
            total_errors = sum(e["error_count"] for e in endpoints)
            avg_response_time = sum(e["avg_response_time_ms"] * e["request_count"] for e in endpoints) / total_requests if total_requests > 0 else 0
            
            return {
                "total_requests": total_requests,
                "total_errors": total_errors,
                "overall_error_rate": round(total_errors / total_requests, 4) if total_requests > 0 else 0,
                "average_response_time_ms": round(avg_response_time, 2),
                "endpoints": endpoints,
                "timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            print(f"Error getting metrics summary: {e}")
            return {
                "total_requests": 0,
                "total_errors": 0,
                "overall_error_rate": 0,
                "average_response_time_ms": 0,
                "endpoints": [],
                "timestamp": datetime.utcnow().isoformat(),
            }
    
    def get_slow_endpoints(self, threshold_ms: float = None) -> List[Dict]:
        """Get endpoints that are slower than threshold"""
        if threshold_ms is None:
            threshold_ms = self.SLOW_API_THRESHOLD_MS
        
        try:
            conn = sqlite3.connect(self.DB_PATH)
            c = conn.cursor()
            
            c.execute("""
                SELECT 
                    endpoint,
                    method,
                    AVG(response_time_ms) as avg_response_time,
                    COUNT(*) as request_count
                FROM performance_metrics
                WHERE timestamp > datetime('now', '-1 hours')
                GROUP BY endpoint, method
                HAVING AVG(response_time_ms) > ?
                ORDER BY avg_response_time DESC
            """, (threshold_ms,))
            
            rows = c.fetchall()
            conn.close()
            
            return [
                {
                    "endpoint": row[0],
                    "method": row[1],
                    "avg_response_time_ms": round(row[2], 2),
                    "request_count": row[3],
                }
                for row in rows
            ]
        except Exception as e:
            print(f"Error getting slow endpoints: {e}")
            return []
    
    def get_high_error_rate_endpoints(self, threshold: float = None) -> List[Dict]:
        """Get endpoints with high error rates"""
        if threshold is None:
            threshold = self.ERROR_RATE_THRESHOLD
        
        try:
            conn = sqlite3.connect(self.DB_PATH)
            c = conn.cursor()
            
            c.execute("""
                SELECT 
                    endpoint,
                    method,
                    COUNT(*) as total_requests,
                    SUM(CASE WHEN error = 1 THEN 1 ELSE 0 END) as error_count
                FROM performance_metrics
                WHERE timestamp > datetime('now', '-1 hours')
                GROUP BY endpoint, method
                HAVING (CAST(SUM(CASE WHEN error = 1 THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*)) > ?
                ORDER BY error_count DESC
            """, (threshold,))
            
            rows = c.fetchall()
            conn.close()
            
            return [
                {
                    "endpoint": row[0],
                    "method": row[1],
                    "total_requests": row[2],
                    "error_count": row[3],
                    "error_rate": round(row[3] / row[2], 4),
                }
                for row in rows
            ]
        except Exception as e:
            print(f"Error getting high error rate endpoints: {e}")
            return []
    
    def get_metrics_over_time(self, endpoint: str = None, hours: int = 24) -> List[Dict]:
        """Get metrics over time for analysis"""
        try:
            conn = sqlite3.connect(self.DB_PATH)
            c = conn.cursor()
            
            if endpoint:
                c.execute("""
                    SELECT 
                        strftime('%Y-%m-%d %H:00:00', timestamp) as hour,
                        COUNT(*) as request_count,
                        AVG(response_time_ms) as avg_response_time,
                        SUM(CASE WHEN error = 1 THEN 1 ELSE 0 END) as error_count
                    FROM performance_metrics
                    WHERE endpoint = ? AND timestamp > datetime('now', '-' || ? || ' hours')
                    GROUP BY hour
                    ORDER BY hour DESC
                """, (endpoint, hours))
            else:
                c.execute("""
                    SELECT 
                        strftime('%Y-%m-%d %H:00:00', timestamp) as hour,
                        COUNT(*) as request_count,
                        AVG(response_time_ms) as avg_response_time,
                        SUM(CASE WHEN error = 1 THEN 1 ELSE 0 END) as error_count
                    FROM performance_metrics
                    WHERE timestamp > datetime('now', '-' || ? || ' hours')
                    GROUP BY hour
                    ORDER BY hour DESC
                """, (hours,))
            
            rows = c.fetchall()
            conn.close()
            
            return [
                {
                    "timestamp": row[0],
                    "request_count": row[1],
                    "avg_response_time_ms": round(row[2], 2),
                    "error_count": row[3],
                }
                for row in rows
            ]
        except Exception as e:
            print(f"Error getting metrics over time: {e}")
            return []


# Global instance
performance_monitor = PerformanceMonitor()
