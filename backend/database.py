"""
Database utilities for SQLite persistence
"""
import sqlite3
import hashlib
import uuid
from datetime import datetime
from typing import Optional, Tuple, List, Dict
import os
import json
from connection_pool import get_pool, PooledConnection

DB_PATH = os.path.join(os.path.dirname(__file__), "fraud.db")


def init_db():
    """Initialize database with users and analyses tables"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            pw_hash TEXT NOT NULL,
            created_at TEXT NOT NULL,
            is_disabled INTEGER DEFAULT 0,
            disabled_at TEXT
        )"""
    )
    
    # Add is_disabled and disabled_at columns if they don't exist
    try:
        c.execute("ALTER TABLE users ADD COLUMN is_disabled INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    try:
        c.execute("ALTER TABLE users ADD COLUMN disabled_at TEXT")
    except sqlite3.OperationalError:
        pass  # Column already exists
    c.execute(
        """CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            text TEXT,
            score INTEGER,
            risk_level TEXT,
            reasons TEXT,
            created_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )"""
    )
    
    # Add user_id column if it doesn't exist
    try:
        c.execute("ALTER TABLE analyses ADD COLUMN user_id TEXT")
    except sqlite3.OperationalError:
        pass  # Column already exists
    c.execute(
        """CREATE TABLE IF NOT EXISTS token_blacklist (
            token TEXT PRIMARY KEY,
            blacklisted_at TEXT NOT NULL
        )"""
    )
    c.execute(
        """CREATE TABLE IF NOT EXISTS rate_limit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rate_limit_key TEXT NOT NULL,
            endpoint TEXT NOT NULL,
            method TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            ip_address TEXT
        )"""
    )
    c.execute(
        """CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id TEXT NOT NULL,
            action TEXT NOT NULL,
            resource_type TEXT NOT NULL,
            resource_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            ip_address TEXT,
            status TEXT DEFAULT 'success',
            details TEXT,
            FOREIGN KEY (admin_id) REFERENCES users(id)
        )"""
    )
    c.execute(
        """CREATE TABLE IF NOT EXISTS notification_preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT UNIQUE NOT NULL,
            email_enabled INTEGER DEFAULT 1,
            high_risk_alerts INTEGER DEFAULT 1,
            daily_digest INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )"""
    )
    
    c.execute(
        """CREATE TABLE IF NOT EXISTS performance_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            endpoint TEXT NOT NULL,
            method TEXT NOT NULL,
            response_time REAL NOT NULL,
            status_code INTEGER,
            timestamp TEXT NOT NULL,
            user_id TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )"""
    )
    
    # Create indexes for efficient querying
    c.execute("CREATE INDEX IF NOT EXISTS idx_audit_logs_admin_id ON audit_logs(admin_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON audit_logs(timestamp)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_audit_logs_action ON audit_logs(action)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_audit_logs_resource_type ON audit_logs(resource_type)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_audit_logs_resource_id ON audit_logs(resource_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_audit_logs_status ON audit_logs(status)")
    
    # Create indexes for analyses table
    c.execute("CREATE INDEX IF NOT EXISTS idx_analyses_user_id ON analyses(user_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_analyses_timestamp ON analyses(created_at)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_analyses_risk_level ON analyses(risk_level)")
    
    # Create indexes for users table
    c.execute("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_users_created_at ON users(created_at)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_users_is_disabled ON users(is_disabled)")
    
    # Create composite indexes for common query patterns
    c.execute("CREATE INDEX IF NOT EXISTS idx_analyses_user_risk ON analyses(user_id, risk_level)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_analyses_user_date ON analyses(user_id, created_at)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_audit_logs_admin_timestamp ON audit_logs(admin_id, timestamp)")
    
    # Create indexes for rate limit logs
    c.execute("CREATE INDEX IF NOT EXISTS idx_rate_limit_logs_key ON rate_limit_logs(rate_limit_key)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_rate_limit_logs_timestamp ON rate_limit_logs(timestamp)")
    
    # Create indexes for notification preferences
    c.execute("CREATE INDEX IF NOT EXISTS idx_notification_prefs_user ON notification_preferences(user_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_notification_prefs_daily_digest ON notification_preferences(daily_digest)")
    
    # Create indexes for performance metrics
    c.execute("CREATE INDEX IF NOT EXISTS idx_performance_metrics_endpoint ON performance_metrics(endpoint)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_performance_metrics_timestamp ON performance_metrics(timestamp)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_performance_metrics_user_id ON performance_metrics(user_id)")
    
    conn.commit()
    conn.close()


def hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
    """Hash password with salt"""
    if not salt:
        salt = uuid.uuid4().hex
    pw_hash = hashlib.sha256((salt + password).encode()).hexdigest()
    return salt, pw_hash


def create_user(email: str, password: str) -> bool:
    """Create new user. Returns False if user already exists"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE email = ?", (email,))
    if c.fetchone():
        conn.close()
        return False
    
    user_id = uuid.uuid4().hex
    salt, pw_hash = hash_password(password)
    c.execute(
        "INSERT INTO users (id, email, salt, pw_hash, created_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, email, salt, pw_hash, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()
    return True


def verify_user(email: str, password: str) -> Optional[Tuple[str, str]]:
    """
    Verify user credentials
    
    Returns:
        Tuple of (user_id, email) if credentials valid, None otherwise
    """
    with PooledConnection() as conn:
        c = conn.cursor()
        c.execute("SELECT id, salt, pw_hash FROM users WHERE email = ?", (email,))
        row = c.fetchone()
    
    if not row:
        return None
    user_id, salt, pw_hash = row
    _, check_hash = hash_password(password, salt)
    if check_hash == pw_hash:
        return (user_id, email)
    return None


def store_analysis(text: str, score: int, level: str, reasons: List[str], user_id: str = None) -> int:
    """Store fraud analysis record. Returns analysis ID"""
    with PooledConnection() as conn:
        c = conn.cursor()
        c.execute(
            "INSERT INTO analyses (user_id, text, score, risk_level, reasons, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, text, score, level, "; ".join(reasons), datetime.utcnow().isoformat()),
        )
        conn.commit()
        rowid = c.lastrowid
    return rowid


def blacklist_token(token: str) -> bool:
    """Add token to blacklist for logout"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO token_blacklist (token, blacklisted_at) VALUES (?, ?)",
            (token, datetime.utcnow().isoformat()),
        )
        conn.commit()
        conn.close()
        return True
    except Exception:
        conn.close()
        return False


def is_token_blacklisted(token: str) -> bool:
    """Check if token is blacklisted"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT token FROM token_blacklist WHERE token = ?", (token,))
    result = c.fetchone()
    conn.close()
    return result is not None


def log_rate_limit_violation(rate_limit_key: str, endpoint: str, method: str, ip_address: str = None) -> bool:
    """
    Log rate limit violation for audit purposes
    
    Args:
        rate_limit_key: The rate limit key (user_id or IP)
        endpoint: The API endpoint that was rate limited
        method: HTTP method (GET, POST, etc.)
        ip_address: Client IP address
    
    Returns:
        True if logged successfully, False otherwise
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO rate_limit_logs (rate_limit_key, endpoint, method, timestamp, ip_address) VALUES (?, ?, ?, ?, ?)",
            (rate_limit_key, endpoint, method, datetime.utcnow().isoformat(), ip_address),
        )
        conn.commit()
        conn.close()
        return True
    except Exception:
        conn.close()
        return False


def disable_user(user_id: str) -> bool:
    """
    Disable a user account
    
    Args:
        user_id: The user ID to disable
    
    Returns:
        True if disabled successfully, False otherwise
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute(
            "UPDATE users SET is_disabled = 1, disabled_at = ? WHERE id = ?",
            (datetime.utcnow().isoformat(), user_id),
        )
        conn.commit()
        conn.close()
        return True
    except Exception:
        conn.close()
        return False


def is_user_disabled(user_id: str) -> bool:
    """
    Check if a user is disabled
    
    Args:
        user_id: The user ID to check
    
    Returns:
        True if user is disabled, False otherwise
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT is_disabled FROM users WHERE id = ?", (user_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return row[0] == 1
    return False


def reset_user_password(user_id: str, new_password: str) -> bool:
    """
    Reset a user's password
    
    Args:
        user_id: The user ID whose password to reset
        new_password: The new password
    
    Returns:
        True if reset successfully, False otherwise
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        salt, pw_hash = hash_password(new_password)
        c.execute(
            "UPDATE users SET salt = ?, pw_hash = ? WHERE id = ?",
            (salt, pw_hash, user_id),
        )
        conn.commit()
        conn.close()
        return True
    except Exception:
        conn.close()
        return False


def get_user_by_id(user_id: str) -> Optional[dict]:
    """
    Get user information by ID
    
    Args:
        user_id: The user ID
    
    Returns:
        User dict with id, email, created_at, is_disabled, or None if not found
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT id, email, created_at, is_disabled, disabled_at FROM users WHERE id = ?",
        (user_id,),
    )
    row = c.fetchone()
    conn.close()
    if row:
        return {
            "id": row[0],
            "email": row[1],
            "created_at": row[2],
            "is_disabled": row[3] == 1,
            "disabled_at": row[4],
        }
    return None


def log_audit_action(
    admin_id: str,
    action: str,
    resource_type: str,
    resource_id: str,
    status: str = "success",
    details: Optional[dict] = None,
    ip_address: Optional[str] = None,
) -> bool:
    """
    Log an admin action for audit purposes
    
    Args:
        admin_id: The admin user ID performing the action
        action: The action performed (e.g., 'disable_user', 'reset_password')
        resource_type: The type of resource (e.g., 'user')
        resource_id: The ID of the resource being acted upon
        status: The status of the action ('success' or 'failure')
        details: Additional details about the action
        ip_address: The IP address of the admin
    
    Returns:
        True if logged successfully, False otherwise
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        import json
        details_str = json.dumps(details) if details else None
        c.execute(
            """INSERT INTO audit_logs 
               (admin_id, action, resource_type, resource_id, timestamp, ip_address, status, details)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                admin_id,
                action,
                resource_type,
                resource_id,
                datetime.utcnow().isoformat(),
                ip_address,
                status,
                details_str,
            ),
        )
        conn.commit()
        conn.close()
        return True
    except Exception:
        conn.close()
        return False


def get_system_stats() -> Dict:
    """
    Get system statistics for admin dashboard
    
    Returns:
        Dictionary with system statistics
    """
    with PooledConnection() as conn:
        c = conn.cursor()
        
        # Get total users
        c.execute("SELECT COUNT(*) FROM users")
        total_users = c.fetchone()[0]
        
        # Get total analyses
        c.execute("SELECT COUNT(*) FROM analyses")
        total_analyses = c.fetchone()[0]
        
        # Get analysis counts by risk level
        c.execute("SELECT risk_level, COUNT(*) FROM analyses GROUP BY risk_level")
        risk_counts = {row[0]: row[1] for row in c.fetchall()}
    
    high_risk_count = risk_counts.get("High Risk", 0)
    suspicious_count = risk_counts.get("Suspicious", 0)
    safe_count = risk_counts.get("Safe", 0)
    
    # Calculate fraud detection rate
    fraud_count = high_risk_count + suspicious_count
    fraud_detection_rate = (fraud_count / total_analyses * 100) if total_analyses > 0 else 0
    
    return {
        "total_users": total_users,
        "total_analyses": total_analyses,
        "fraud_detection_rate": round(fraud_detection_rate, 2),
        "high_risk_count": high_risk_count,
        "suspicious_count": suspicious_count,
        "safe_count": safe_count,
    }


def get_all_users(page: int = 1, per_page: int = 20) -> Tuple[List[Dict], int]:
    """
    Get paginated list of all users
    
    Args:
        page: Page number (1-indexed)
        per_page: Number of items per page
    
    Returns:
        Tuple of (users list, total count)
    """
    with PooledConnection() as conn:
        c = conn.cursor()
        
        # Get total count
        c.execute("SELECT COUNT(*) FROM users")
        total_count = c.fetchone()[0]
        
        # Get paginated users
        offset = (page - 1) * per_page
        c.execute(
            """SELECT id, email, created_at, is_disabled FROM users 
               ORDER BY created_at DESC LIMIT ? OFFSET ?""",
            (per_page, offset)
        )
        rows = c.fetchall()
    
    users = []
    for row in rows:
        user_id, email, created_at, is_disabled = row
        
        # Get analysis count for this user
        with PooledConnection() as conn:
            c = conn.cursor()
            c.execute("SELECT COUNT(*) FROM analyses WHERE user_id = ?", (user_id,))
            analysis_count = c.fetchone()[0]
        
        users.append({
            "id": user_id,
            "email": email,
            "created_at": created_at,
            "is_disabled": is_disabled == 1,
            "analysis_count": analysis_count,
        })
    
    return users, total_count


def get_user_analysis_stats(user_id: str) -> Dict:
    """
    Get analysis statistics for a specific user
    
    Args:
        user_id: The user ID
    
    Returns:
        Dictionary with user's analysis statistics
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Get total analyses (simplified - would need user_id in analyses table)
    c.execute("SELECT COUNT(*) FROM analyses")
    analysis_count = c.fetchone()[0]
    
    # Get analysis counts by risk level
    c.execute("SELECT risk_level, COUNT(*) FROM analyses GROUP BY risk_level")
    risk_counts = {row[0]: row[1] for row in c.fetchall()}
    
    high_risk_count = risk_counts.get("High Risk", 0)
    suspicious_count = risk_counts.get("Suspicious", 0)
    safe_count = risk_counts.get("Safe", 0)
    
    # Get last analysis timestamp
    c.execute("SELECT created_at FROM analyses ORDER BY created_at DESC LIMIT 1")
    last_analysis = c.fetchone()
    last_analysis_at = last_analysis[0] if last_analysis else None
    
    conn.close()
    
    return {
        "analysis_count": analysis_count,
        "high_risk_count": high_risk_count,
        "suspicious_count": suspicious_count,
        "safe_count": safe_count,
        "last_analysis_at": last_analysis_at,
    }


def get_or_create_notification_preferences(user_id: str) -> Dict:
    """
    Get notification preferences for a user, creating defaults if they don't exist
    
    Args:
        user_id: The user ID
    
    Returns:
        Dictionary with notification preferences
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Try to get existing preferences
    c.execute(
        "SELECT email_enabled, high_risk_alerts, daily_digest FROM notification_preferences WHERE user_id = ?",
        (user_id,)
    )
    row = c.fetchone()
    
    if row:
        conn.close()
        return {
            "user_id": user_id,
            "email_enabled": row[0] == 1,
            "high_risk_alerts": row[1] == 1,
            "daily_digest": row[2] == 1,
        }
    
    # Create default preferences
    now = datetime.utcnow().isoformat()
    c.execute(
        """INSERT INTO notification_preferences 
           (user_id, email_enabled, high_risk_alerts, daily_digest, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (user_id, 1, 1, 0, now, now)
    )
    conn.commit()
    conn.close()
    
    return {
        "user_id": user_id,
        "email_enabled": True,
        "high_risk_alerts": True,
        "daily_digest": False,
    }


def update_notification_preferences(
    user_id: str,
    email_enabled: Optional[bool] = None,
    high_risk_alerts: Optional[bool] = None,
    daily_digest: Optional[bool] = None
) -> bool:
    """
    Update notification preferences for a user
    
    Args:
        user_id: The user ID
        email_enabled: Whether email notifications are enabled
        high_risk_alerts: Whether high-risk alerts are enabled
        daily_digest: Whether daily digest is enabled
    
    Returns:
        True if updated successfully, False otherwise
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    try:
        # Ensure preferences exist
        get_or_create_notification_preferences(user_id)
        
        # Build update query dynamically
        updates = []
        params = []
        
        if email_enabled is not None:
            updates.append("email_enabled = ?")
            params.append(1 if email_enabled else 0)
        
        if high_risk_alerts is not None:
            updates.append("high_risk_alerts = ?")
            params.append(1 if high_risk_alerts else 0)
        
        if daily_digest is not None:
            updates.append("daily_digest = ?")
            params.append(1 if daily_digest else 0)
        
        if not updates:
            conn.close()
            return True
        
        updates.append("updated_at = ?")
        params.append(datetime.utcnow().isoformat())
        params.append(user_id)
        
        query = f"UPDATE notification_preferences SET {', '.join(updates)} WHERE user_id = ?"
        c.execute(query, params)
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        conn.close()
        print(f"Error updating preferences: {str(e)}")
        return False


def get_user_analyses_last_24h(user_id: str) -> Dict:
    """
    Get analysis statistics for a user from the last 24 hours
    
    Args:
        user_id: The user ID
    
    Returns:
        Dictionary with analysis counts by risk level
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Calculate timestamp for 24 hours ago
    from datetime import timedelta
    cutoff_time = (datetime.utcnow() - timedelta(hours=24)).isoformat()
    
    # Get analysis counts by risk level for this user in last 24 hours
    c.execute(
        """SELECT risk_level, COUNT(*) FROM analyses 
           WHERE user_id = ? AND created_at > ?
           GROUP BY risk_level""",
        (user_id, cutoff_time)
    )
    risk_counts = {row[0]: row[1] for row in c.fetchall()}
    
    high_risk_count = risk_counts.get("High Risk", 0)
    suspicious_count = risk_counts.get("Suspicious", 0)
    safe_count = risk_counts.get("Safe", 0)
    total_analyses = high_risk_count + suspicious_count + safe_count
    
    conn.close()
    
    return {
        "total_analyses": total_analyses,
        "high_risk_count": high_risk_count,
        "suspicious_count": suspicious_count,
        "safe_count": safe_count,
    }


def get_all_users_with_daily_digest() -> List[Tuple[str, str]]:
    """
    Get all users who have daily digest enabled
    
    Returns:
        List of tuples (user_id, email)
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute(
        """SELECT u.id, u.email FROM users u
           JOIN notification_preferences np ON u.id = np.user_id
           WHERE np.daily_digest = 1 AND u.is_disabled = 0"""
    )
    rows = c.fetchall()
    conn.close()
    
    return rows



def get_fraud_trends(start_date: str, end_date: str, granularity: str = 'daily') -> List[Dict]:
    """
    Get fraud trends aggregated by date
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        granularity: 'daily', 'weekly', or 'monthly'
    
    Returns:
        List of trend data points
    """
    from query_cache import get_analytics_cache
    
    # Try to get from cache
    cache = get_analytics_cache()
    cached_trends = cache.get_trends(start_date, end_date)
    if cached_trends is not None:
        return cached_trends
    
    with PooledConnection() as conn:
        c = conn.cursor()
        
        # Build date grouping based on granularity
        if granularity == 'daily':
            date_format = "DATE(created_at)"
        elif granularity == 'weekly':
            date_format = "strftime('%Y-W%W', created_at)"
        elif granularity == 'monthly':
            date_format = "strftime('%Y-%m', created_at)"
        else:
            date_format = "DATE(created_at)"
        
        # Query analyses grouped by date
        query = f"""
            SELECT 
                {date_format} as date,
                COUNT(*) as total_analyses,
                SUM(CASE WHEN risk_level = 'High Risk' THEN 1 ELSE 0 END) as high_risk_count,
                SUM(CASE WHEN risk_level = 'Suspicious' THEN 1 ELSE 0 END) as suspicious_count,
                SUM(CASE WHEN risk_level = 'Safe' THEN 1 ELSE 0 END) as safe_count
            FROM analyses
            WHERE DATE(created_at) >= ? AND DATE(created_at) <= ?
            GROUP BY {date_format}
            ORDER BY date ASC
        """
        
        c.execute(query, (start_date, end_date))
        rows = c.fetchall()
    
    trends = []
    for row in rows:
        trends.append({
            "date": row[0],
            "total_analyses": row[1] or 0,
            "high_risk_count": row[2] or 0,
            "suspicious_count": row[3] or 0,
            "safe_count": row[4] or 0,
        })
    
    # Cache the results
    cache.set_trends(start_date, end_date, trends)
    
    return trends


def get_threat_analysis(start_date: str, end_date: str) -> Dict:
    """
    Analyze threats by categorizing fraud types
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
    
    Returns:
        Dictionary with threat analysis data
    """
    from query_cache import get_analytics_cache
    
    # Try to get from cache
    cache = get_analytics_cache()
    cached_threats = cache.get_threat_analysis(start_date, end_date)
    if cached_threats is not None:
        return cached_threats
    
    with PooledConnection() as conn:
        c = conn.cursor()
        
        # Get all analyses in date range
        c.execute(
            """SELECT reasons FROM analyses 
               WHERE DATE(created_at) >= ? AND DATE(created_at) <= ?""",
            (start_date, end_date)
        )
        rows = c.fetchall()
    
    # Count threat categories from reasons
    threat_counts = {}
    total_analyses = len(rows)
    
    for row in rows:
        if row[0]:
            reasons = row[0].split("; ")
            for reason in reasons:
                reason = reason.strip()
                if reason:
                    threat_counts[reason] = threat_counts.get(reason, 0) + 1
    
    # Calculate percentages and trends
    threats = []
    for threat, count in sorted(threat_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_analyses * 100) if total_analyses > 0 else 0
        threats.append({
            "category": threat,
            "count": count,
            "percentage": round(percentage, 2),
            "trend": "stable",  # Simplified - would need historical data for real trend
        })
    
    result = {
        "threats": threats,
        "total_analyses": total_analyses,
    }
    
    # Cache the results
    cache.set_threat_analysis(start_date, end_date, result)
    
    return result


def get_user_fraud_trends(user_id: str, start_date: str, end_date: str, granularity: str = 'daily') -> List[Dict]:
    """
    Get fraud trends for a specific user
    
    Args:
        user_id: The user ID
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        granularity: 'daily', 'weekly', or 'monthly'
    
    Returns:
        List of trend data points
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Build date grouping based on granularity
    if granularity == 'daily':
        date_format = "DATE(created_at)"
    elif granularity == 'weekly':
        date_format = "strftime('%Y-W%W', created_at)"
    elif granularity == 'monthly':
        date_format = "strftime('%Y-%m', created_at)"
    else:
        date_format = "DATE(created_at)"
    
    # Query analyses grouped by date for specific user
    query = f"""
        SELECT 
            {date_format} as date,
            COUNT(*) as total_analyses,
            SUM(CASE WHEN risk_level = 'High Risk' THEN 1 ELSE 0 END) as high_risk_count,
            SUM(CASE WHEN risk_level = 'Suspicious' THEN 1 ELSE 0 END) as suspicious_count,
            SUM(CASE WHEN risk_level = 'Safe' THEN 1 ELSE 0 END) as safe_count
        FROM analyses
        WHERE user_id = ? AND DATE(created_at) >= ? AND DATE(created_at) <= ?
        GROUP BY {date_format}
        ORDER BY date ASC
    """
    
    c.execute(query, (user_id, start_date, end_date))
    rows = c.fetchall()
    conn.close()
    
    trends = []
    for row in rows:
        trends.append({
            "date": row[0],
            "total_analyses": row[1] or 0,
            "high_risk_count": row[2] or 0,
            "suspicious_count": row[3] or 0,
            "safe_count": row[4] or 0,
        })
    
    return trends


def get_user_analyses(
    user_id: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    risk_levels: Optional[List[str]] = None
) -> List[Dict]:
    """
    Get user's analyses with optional filtering
    
    Args:
        user_id: The user ID
        start_date: Start date in YYYY-MM-DD format (optional)
        end_date: End date in YYYY-MM-DD format (optional)
        risk_levels: List of risk levels to include (optional)
    
    Returns:
        List of analysis records
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Build query
    query = "SELECT id, text, score, risk_level, reasons, created_at FROM analyses WHERE user_id = ?"
    params = [user_id]
    
    # Add date filters
    if start_date:
        query += " AND DATE(created_at) >= ?"
        params.append(start_date)
    
    if end_date:
        query += " AND DATE(created_at) <= ?"
        params.append(end_date)
    
    # Add risk level filter
    if risk_levels:
        placeholders = ','.join('?' * len(risk_levels))
        query += f" AND risk_level IN ({placeholders})"
        params.extend(risk_levels)
    
    query += " ORDER BY created_at DESC"
    
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    
    analyses = []
    for row in rows:
        analyses.append({
            'id': row[0],
            'text': row[1],
            'score': row[2],
            'risk_level': row[3],
            'reasons': row[4],
            'created_at': row[5],
        })
    
    return analyses


def get_user_analysis_count(
    user_id: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    risk_levels: Optional[List[str]] = None
) -> int:
    """
    Get count of user's analyses with optional filtering
    
    Args:
        user_id: The user ID
        start_date: Start date in YYYY-MM-DD format (optional)
        end_date: End date in YYYY-MM-DD format (optional)
        risk_levels: List of risk levels to include (optional)
    
    Returns:
        Count of analyses
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Build query
    query = "SELECT COUNT(*) FROM analyses WHERE user_id = ?"
    params = [user_id]
    
    # Add date filters
    if start_date:
        query += " AND DATE(created_at) >= ?"
        params.append(start_date)
    
    if end_date:
        query += " AND DATE(created_at) <= ?"
        params.append(end_date)
    
    # Add risk level filter
    if risk_levels:
        placeholders = ','.join('?' * len(risk_levels))
        query += f" AND risk_level IN ({placeholders})"
        params.extend(risk_levels)
    
    c.execute(query, params)
    count = c.fetchone()[0]
    conn.close()
    
    return count


def get_audit_logs(
    user_id: Optional[str] = None,
    action: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = 1,
    per_page: int = 20
) -> Tuple[List[Dict], int]:
    """
    Get paginated audit logs with optional filtering
    
    Args:
        user_id: Filter by admin user ID (optional)
        action: Filter by action type (optional)
        start_date: Filter by start date in YYYY-MM-DD format (optional)
        end_date: Filter by end date in YYYY-MM-DD format (optional)
        page: Page number (1-indexed)
        per_page: Number of items per page
    
    Returns:
        Tuple of (audit logs list, total count)
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Build base query
    query = "SELECT id, admin_id, action, resource_type, resource_id, timestamp, ip_address, status, details FROM audit_logs WHERE 1=1"
    params = []
    
    # Add filters
    if user_id:
        query += " AND admin_id = ?"
        params.append(user_id)
    
    if action:
        query += " AND action = ?"
        params.append(action)
    
    if start_date:
        query += " AND DATE(timestamp) >= ?"
        params.append(start_date)
    
    if end_date:
        query += " AND DATE(timestamp) <= ?"
        params.append(end_date)
    
    # Get total count
    count_query = f"SELECT COUNT(*) FROM ({query})"
    c.execute(count_query, params)
    total_count = c.fetchone()[0]
    
    # Add ordering and pagination
    query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
    offset = (page - 1) * per_page
    params.extend([per_page, offset])
    
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    
    logs = []
    for row in rows:
        details = None
        if row[8]:
            try:
                details = json.loads(row[8])
            except:
                details = row[8]
        
        logs.append({
            "id": row[0],
            "admin_id": row[1],
            "action": row[2],
            "resource_type": row[3],
            "resource_id": row[4],
            "timestamp": row[5],
            "ip_address": row[6],
            "status": row[7],
            "details": details,
        })
    
    return logs, total_count


def verify_index_effectiveness() -> Dict:
    """
    Verify that indexes are being used effectively by checking query plans
    
    Returns:
        Dictionary with index effectiveness metrics
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    results = {
        "indexes_verified": [],
        "query_plans": {},
        "recommendations": []
    }
    
    # Test queries that should use indexes
    test_queries = [
        ("SELECT * FROM analyses WHERE user_id = ?", ("test-user",), "analyses.user_id index"),
        ("SELECT * FROM analyses WHERE risk_level = ?", ("High Risk",), "analyses.risk_level index"),
        ("SELECT * FROM audit_logs WHERE admin_id = ?", ("admin-id",), "audit_logs.admin_id index"),
        ("SELECT * FROM audit_logs WHERE timestamp > ?", ("2024-01-01",), "audit_logs.timestamp index"),
        ("SELECT * FROM users WHERE email = ?", ("test@example.com",), "users.email index"),
    ]
    
    for query, params, index_name in test_queries:
        try:
            # Get query plan
            c.execute(f"EXPLAIN QUERY PLAN {query}", params)
            plan = c.fetchone()
            results["query_plans"][index_name] = str(plan)
            
            # Check if index is being used (look for "SEARCH" in plan)
            if plan and "SEARCH" in str(plan):
                results["indexes_verified"].append(index_name)
        except Exception as e:
            results["recommendations"].append(f"Could not verify {index_name}: {str(e)}")
    
    conn.close()
    return results


def get_database_statistics() -> Dict:
    """
    Get database statistics including table sizes and index information
    
    Returns:
        Dictionary with database statistics
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    stats = {
        "tables": {},
        "indexes": [],
        "total_size_bytes": 0
    }
    
    # Get table information
    c.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = c.fetchall()
    
    for table in tables:
        table_name = table[0]
        c.execute(f"SELECT COUNT(*) FROM {table_name}")
        row_count = c.fetchone()[0]
        
        # Get table size
        c.execute(f"SELECT page_count * page_size FROM pragma_page_count(), pragma_page_size()")
        try:
            size = c.fetchone()[0]
        except:
            size = 0
        
        stats["tables"][table_name] = {
            "row_count": row_count,
            "size_bytes": size
        }
    
    # Get index information
    c.execute("SELECT name FROM sqlite_master WHERE type='index'")
    indexes = c.fetchall()
    stats["indexes"] = [idx[0] for idx in indexes]
    
    # Get total database size
    c.execute("SELECT page_count * page_size FROM pragma_page_count(), pragma_page_size()")
    try:
        stats["total_size_bytes"] = c.fetchone()[0]
    except:
        stats["total_size_bytes"] = 0
    
    conn.close()
    return stats
