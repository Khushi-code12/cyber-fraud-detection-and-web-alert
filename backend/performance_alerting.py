"""
Performance Alerting Module

Monitors performance metrics and generates alerts when thresholds are exceeded.
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional
from performance_monitor import performance_monitor


class PerformanceAlert:
    """Data class for performance alerts"""
    
    def __init__(self):
        self.alert_type: str = ""  # 'slow_query', 'high_error_rate', 'slow_endpoint'
        self.severity: str = ""    # 'warning', 'critical'
        self.message: str = ""
        self.endpoint: Optional[str] = None
        self.threshold: float = 0.0
        self.actual_value: float = 0.0
        self.timestamp: str = ""


class PerformanceAlerter:
    """Monitors performance and generates alerts"""
    
    DB_PATH = os.path.join(os.path.dirname(__file__), "fraud.db")
    
    # Alert thresholds
    SLOW_QUERY_THRESHOLD_MS = 100
    SLOW_ENDPOINT_THRESHOLD_MS = 500
    ERROR_RATE_THRESHOLD = 0.05  # 5%
    
    def __init__(self):
        self._init_db()
    
    def _init_db(self):
        """Initialize alerts table"""
        conn = sqlite3.connect(self.DB_PATH)
        c = conn.cursor()
        
        c.execute("""
            CREATE TABLE IF NOT EXISTS performance_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alert_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT NOT NULL,
                endpoint TEXT,
                threshold REAL,
                actual_value REAL,
                timestamp TEXT NOT NULL,
                acknowledged BOOLEAN DEFAULT 0
            )
        """)
        
        # Create index for efficient querying
        c.execute("""
            CREATE INDEX IF NOT EXISTS idx_alerts_timestamp 
            ON performance_alerts(timestamp)
        """)
        
        c.execute("""
            CREATE INDEX IF NOT EXISTS idx_alerts_acknowledged 
            ON performance_alerts(acknowledged)
        """)
        
        conn.commit()
        conn.close()
    
    def check_and_alert(self) -> List[PerformanceAlert]:
        """Check performance metrics and generate alerts"""
        alerts = []
        
        # Check for slow endpoints
        slow_endpoints = performance_monitor.get_slow_endpoints(
            threshold_ms=self.SLOW_ENDPOINT_THRESHOLD_MS
        )
        for endpoint in slow_endpoints:
            alert = PerformanceAlert()
            alert.alert_type = "slow_endpoint"
            alert.severity = "warning"
            alert.endpoint = f"{endpoint['method']} {endpoint['endpoint']}"
            alert.threshold = self.SLOW_ENDPOINT_THRESHOLD_MS
            alert.actual_value = endpoint['avg_response_time_ms']
            alert.message = f"Endpoint {alert.endpoint} is slow: {alert.actual_value}ms (threshold: {alert.threshold}ms)"
            alert.timestamp = datetime.utcnow().isoformat()
            
            alerts.append(alert)
            self._store_alert(alert)
        
        # Check for high error rates
        error_endpoints = performance_monitor.get_high_error_rate_endpoints(
            threshold=self.ERROR_RATE_THRESHOLD
        )
        for endpoint in error_endpoints:
            alert = PerformanceAlert()
            alert.alert_type = "high_error_rate"
            alert.severity = "critical"
            alert.endpoint = f"{endpoint['method']} {endpoint['endpoint']}"
            alert.threshold = self.ERROR_RATE_THRESHOLD
            alert.actual_value = endpoint['error_rate']
            alert.message = f"Endpoint {alert.endpoint} has high error rate: {alert.actual_value:.2%} (threshold: {alert.threshold:.2%})"
            alert.timestamp = datetime.utcnow().isoformat()
            
            alerts.append(alert)
            self._store_alert(alert)
        
        return alerts
    
    def _store_alert(self, alert: PerformanceAlert) -> None:
        """Store alert in database"""
        try:
            conn = sqlite3.connect(self.DB_PATH)
            c = conn.cursor()
            
            c.execute("""
                INSERT INTO performance_alerts 
                (alert_type, severity, message, endpoint, threshold, actual_value, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                alert.alert_type,
                alert.severity,
                alert.message,
                alert.endpoint,
                alert.threshold,
                alert.actual_value,
                alert.timestamp
            ))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error storing alert: {e}")
    
    def get_active_alerts(self) -> List[Dict]:
        """Get unacknowledged alerts"""
        try:
            conn = sqlite3.connect(self.DB_PATH)
            c = conn.cursor()
            
            c.execute("""
                SELECT 
                    id,
                    alert_type,
                    severity,
                    message,
                    endpoint,
                    threshold,
                    actual_value,
                    timestamp
                FROM performance_alerts
                WHERE acknowledged = 0
                ORDER BY timestamp DESC
                LIMIT 100
            """)
            
            rows = c.fetchall()
            conn.close()
            
            return [
                {
                    "id": row[0],
                    "alert_type": row[1],
                    "severity": row[2],
                    "message": row[3],
                    "endpoint": row[4],
                    "threshold": row[5],
                    "actual_value": row[6],
                    "timestamp": row[7],
                }
                for row in rows
            ]
        except Exception as e:
            print(f"Error getting active alerts: {e}")
            return []
    
    def get_alert_history(self, hours: int = 24, limit: int = 100) -> List[Dict]:
        """Get alert history"""
        try:
            conn = sqlite3.connect(self.DB_PATH)
            c = conn.cursor()
            
            c.execute("""
                SELECT 
                    id,
                    alert_type,
                    severity,
                    message,
                    endpoint,
                    threshold,
                    actual_value,
                    timestamp,
                    acknowledged
                FROM performance_alerts
                WHERE timestamp > datetime('now', '-' || ? || ' hours')
                ORDER BY timestamp DESC
                LIMIT ?
            """, (hours, limit))
            
            rows = c.fetchall()
            conn.close()
            
            return [
                {
                    "id": row[0],
                    "alert_type": row[1],
                    "severity": row[2],
                    "message": row[3],
                    "endpoint": row[4],
                    "threshold": row[5],
                    "actual_value": row[6],
                    "timestamp": row[7],
                    "acknowledged": bool(row[8]),
                }
                for row in rows
            ]
        except Exception as e:
            print(f"Error getting alert history: {e}")
            return []
    
    def acknowledge_alert(self, alert_id: int) -> bool:
        """Mark alert as acknowledged"""
        try:
            conn = sqlite3.connect(self.DB_PATH)
            c = conn.cursor()
            
            c.execute(
                "UPDATE performance_alerts SET acknowledged = 1 WHERE id = ?",
                (alert_id,)
            )
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error acknowledging alert: {e}")
            return False
    
    def get_alert_summary(self) -> Dict:
        """Get summary of alerts"""
        try:
            conn = sqlite3.connect(self.DB_PATH)
            c = conn.cursor()
            
            # Get counts by severity
            c.execute("""
                SELECT severity, COUNT(*) as count
                FROM performance_alerts
                WHERE acknowledged = 0
                GROUP BY severity
            """)
            
            severity_counts = {}
            for row in c.fetchall():
                severity_counts[row[0]] = row[1]
            
            # Get counts by type
            c.execute("""
                SELECT alert_type, COUNT(*) as count
                FROM performance_alerts
                WHERE acknowledged = 0
                GROUP BY alert_type
            """)
            
            type_counts = {}
            for row in c.fetchall():
                type_counts[row[0]] = row[1]
            
            # Get total unacknowledged
            c.execute("SELECT COUNT(*) FROM performance_alerts WHERE acknowledged = 0")
            total_unacknowledged = c.fetchone()[0]
            
            conn.close()
            
            return {
                "total_unacknowledged": total_unacknowledged,
                "by_severity": severity_counts,
                "by_type": type_counts,
            }
        except Exception as e:
            print(f"Error getting alert summary: {e}")
            return {
                "total_unacknowledged": 0,
                "by_severity": {},
                "by_type": {},
            }


# Global instance
performance_alerter = PerformanceAlerter()
