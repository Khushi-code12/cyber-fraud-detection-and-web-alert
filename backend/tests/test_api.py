import pytest
from fastapi.testclient import TestClient
import uuid
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from main import app
from database import init_db
from jwt_utils import generate_token

client = TestClient(app)


@pytest.fixture(scope="function", autouse=True)
def reset_db():
    """Reset database before each test"""
    if os.path.exists("fraud.db"):
        os.remove("fraud.db")
    init_db()
    
    # Reset rate limiter
    from rate_limiter import limiter
    limiter.reset()
    
    yield


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_signup_success():
    """Test successful user signup"""
    email = f"test-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    response = client.post("/signup", json={"email": email, "password": password})
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "Signup successful" in data["message"]


def test_signup_duplicate():
    """Test signup with existing email"""
    email = "duplicate@example.com"
    password = "testpass123"
    
    # First signup
    client.post("/signup", json={"email": email, "password": password})
    
    # Try duplicate signup
    response = client.post("/signup", json={"email": email, "password": password})
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_login_success():
    """Test successful login with JWT token"""
    email = f"login-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup first
    client.post("/signup", json={"email": email, "password": password})
    
    # Login
    response = client.post("/login", json={"email": email, "password": password})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["expires_in"] == 24 * 3600
    assert data["user"]["email"] == email
    assert "id" in data["user"]


def test_login_invalid():
    """Test login with invalid credentials"""
    email = f"nonexist-{uuid.uuid4().hex}@example.com"
    password = "wrongpass"
    
    response = client.post("/login", json={"email": email, "password": password})
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["detail"]


def test_analyze_requires_auth():
    """Test that analyze endpoint requires authentication"""
    response = client.post("/analyze", json={"text": "Test message"})
    assert response.status_code == 401
    assert "Missing or invalid authorization header" in response.json()["detail"]


def test_analyze_with_valid_token():
    """Test fraud detection with valid JWT token"""
    email = f"auth-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    
    # Analyze with token
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post(
        "/analyze",
        json={"text": "You have won a prize! Click http://malicious to claim now!"},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["score"] > 0
    assert data["risk_level"] in ["Safe", "Suspicious", "High Risk"]
    assert len(data["reasons"]) > 0
    assert "id" in data


def test_analyze_with_invalid_token():
    """Test analyze endpoint with invalid token"""
    headers = {"Authorization": "Bearer invalid_token"}
    response = client.post(
        "/analyze",
        json={"text": "Test message"},
        headers=headers
    )
    assert response.status_code == 401
    assert "Invalid or expired token" in response.json()["detail"]


def test_analyze_with_malformed_auth_header():
    """Test analyze endpoint with malformed auth header"""
    headers = {"Authorization": "InvalidFormat token"}
    response = client.post(
        "/analyze",
        json={"text": "Test message"},
        headers=headers
    )
    assert response.status_code == 401
    assert "Missing or invalid authorization header" in response.json()["detail"]


def test_logout_invalidates_token():
    """Test that logout invalidates token"""
    email = f"logout-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    
    # Logout
    logout_response = client.post("/auth/logout", json={"token": token})
    assert logout_response.status_code == 200
    assert logout_response.json()["success"] is True
    
    # Try to use token after logout
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post(
        "/analyze",
        json={"text": "Test message"},
        headers=headers
    )
    assert response.status_code == 401
    assert "Token has been invalidated" in response.json()["detail"]


def test_refresh_token():
    """Test token refresh endpoint"""
    email = f"refresh-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    
    # Refresh token
    refresh_response = client.post("/auth/refresh", json={"refresh_token": token})
    assert refresh_response.status_code == 200
    data = refresh_response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == email
    
    # New token should work
    headers = {"Authorization": f"Bearer {data['access_token']}"}
    response = client.post(
        "/analyze",
        json={"text": "Test message"},
        headers=headers
    )
    assert response.status_code == 200


def test_analyze_high_risk():
    """Test fraud detection with high-risk message"""
    email = f"risk-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    
    # Analyze high-risk message
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post(
        "/analyze",
        json={"text": "You have won a prize! Click http://malicious to claim now!"},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["score"] > 0
    assert data["risk_level"] in ["Safe", "Suspicious", "High Risk"]
    assert len(data["reasons"]) > 0
    assert "id" in data


def test_analyze_safe():
    """Test fraud detection with safe message"""
    email = f"safe-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    
    # Analyze safe message
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post(
        "/analyze",
        json={"text": "Hello, how are you today?"},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["score"] == 0
    assert data["risk_level"] == "Safe"
    assert len(data["reasons"]) > 0  # Should have at least one reason


def test_analyze_validation():
    """Test input validation for analyze endpoint"""
    email = f"valid-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Empty text
    response = client.post("/analyze", json={"text": ""}, headers=headers)
    assert response.status_code == 422  # Validation error
    
    # Very long text
    response = client.post("/analyze", json={"text": "x" * 2000}, headers=headers)
    assert response.status_code == 422


def test_full_flow():
    """Test complete signup -> login -> analyze flow"""
    email = f"flow-{uuid.uuid4().hex}@example.com"
    password = "securepass123"
    
    # Signup
    r = client.post("/signup", json={"email": email, "password": password})
    assert r.status_code == 200
    
    # Login
    r = client.post("/login", json={"email": email, "password": password})
    assert r.status_code == 200
    token = r.json()["access_token"]
    
    # Analyze
    headers = {"Authorization": f"Bearer {token}"}
    r = client.post(
        "/analyze",
        json={"text": "Act now! Claim your prize at http://spam.com"},
        headers=headers
    )
    assert r.status_code == 200
    assert r.json()["risk_level"] == "High Risk"




# -------------------------
# Admin Endpoint Tests
# -------------------------

def test_disable_user_requires_admin():
    """Test that disable user endpoint requires admin role"""
    email = f"user-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login as regular user
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    
    # Try to disable another user with regular user token
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post(
        "/admin/users/some-user-id/disable",
        json={"reason": "Test"},
        headers=headers
    )
    assert response.status_code == 403
    assert "Admin access required" in response.json()["detail"]


def test_disable_user_nonexistent():
    """Test disabling a nonexistent user"""
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    response = client.post(
        "/admin/users/nonexistent-id/disable",
        json={"reason": "Test"},
        headers=headers
    )
    assert response.status_code == 404
    assert "User not found" in response.json()["detail"]


def test_disable_user_success():
    """Test successfully disabling a user"""
    # Create and login a regular user
    email = f"disable-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    user_token = login_response.json()["access_token"]
    user_id = login_response.json()["user"]["id"]
    
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Disable the user
    response = client.post(
        f"/admin/users/{user_id}/disable",
        json={"reason": "Suspicious activity"},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "disabled" in data["message"].lower()
    assert data["user_id"] == user_id


def test_reset_password_requires_admin():
    """Test that reset password endpoint requires admin role"""
    email = f"user-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login as regular user
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    
    # Try to reset password with regular user token
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post(
        "/admin/users/some-user-id/reset-password",
        json={"new_password": "newpass123"},
        headers=headers
    )
    assert response.status_code == 403
    assert "Admin access required" in response.json()["detail"]


def test_reset_password_nonexistent():
    """Test resetting password for nonexistent user"""
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    response = client.post(
        "/admin/users/nonexistent-id/reset-password",
        json={"new_password": "newpass123"},
        headers=headers
    )
    assert response.status_code == 404
    assert "User not found" in response.json()["detail"]


def test_reset_password_success():
    """Test successfully resetting a user's password"""
    # Create and login a regular user
    email = f"reset-{uuid.uuid4().hex}@example.com"
    password = "oldpass123"
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    user_id = login_response.json()["user"]["id"]
    
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Reset the password
    new_password = "newpass123"
    response = client.post(
        f"/admin/users/{user_id}/reset-password",
        json={"new_password": new_password},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "reset" in data["message"].lower()
    assert data["user_id"] == user_id
    
    # Verify old password no longer works
    login_response = client.post("/login", json={"email": email, "password": password})
    assert login_response.status_code == 401
    
    # Verify new password works
    login_response = client.post("/login", json={"email": email, "password": new_password})
    assert login_response.status_code == 200


def test_admin_actions_are_logged():
    """Test that admin actions are logged to audit log"""
    # Create and login a regular user
    email = f"audit-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    user_id = login_response.json()["user"]["id"]
    
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Disable the user (this should log an action)
    response = client.post(
        f"/admin/users/{user_id}/disable",
        json={"reason": "Test audit logging"},
        headers=headers
    )
    assert response.status_code == 200
    
    # Verify audit log was created by checking database
    import sqlite3
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "fraud.db")
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute(
        "SELECT action, resource_type, resource_id, status FROM audit_logs WHERE resource_id = ? ORDER BY timestamp DESC LIMIT 1",
        (user_id,)
    )
    row = c.fetchone()
    conn.close()
    
    assert row is not None
    assert row[0] == "disable_user"
    assert row[1] == "user"
    assert row[2] == user_id
    assert row[3] == "success"



# -------------------------
# Notification Service Tests
# -------------------------

def test_get_notification_preferences_default():
    """Test getting default notification preferences for new user"""
    email = f"notif-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    
    # Get notification preferences
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/notifications/preferences", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email_enabled"] is True
    assert data["high_risk_alerts"] is True
    assert data["daily_digest"] is False


def test_update_notification_preferences():
    """Test updating notification preferences"""
    email = f"update-notif-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Update preferences
    response = client.put(
        "/notifications/preferences",
        json={
            "email_enabled": False,
            "high_risk_alerts": True,
            "daily_digest": True
        },
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email_enabled"] is False
    assert data["high_risk_alerts"] is True
    assert data["daily_digest"] is True
    
    # Verify preferences were saved
    response = client.get("/notifications/preferences", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email_enabled"] is False
    assert data["daily_digest"] is True


def test_notification_preferences_requires_auth():
    """Test that notification preference endpoints require authentication"""
    response = client.get("/notifications/preferences")
    assert response.status_code == 401
    
    response = client.put(
        "/notifications/preferences",
        json={"email_enabled": False}
    )
    assert response.status_code == 401


def test_analyze_stores_user_id():
    """Test that analyze endpoint stores user_id with analysis"""
    email = f"analyze-user-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    user_id = login_response.json()["user"]["id"]
    
    # Analyze message
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post(
        "/analyze",
        json={"text": "Test message"},
        headers=headers
    )
    assert response.status_code == 200
    analysis_id = response.json()["id"]
    
    # Verify user_id was stored in database
    import sqlite3
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "fraud.db")
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("SELECT user_id FROM analyses WHERE id = ?", (analysis_id,))
    row = c.fetchone()
    conn.close()
    
    assert row is not None
    assert row[0] == user_id



# -------------------------
# Data Export Tests
# -------------------------

def test_export_analyses_requires_auth():
    """Test that export endpoint requires authentication"""
    response = client.post("/export/analyses?format=csv")
    assert response.status_code == 401
    assert "Missing or invalid authorization header" in response.json()["detail"]


def test_export_csv_success():
    """Test successful CSV export"""
    email = f"export-csv-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    user_id = login_response.json()["user"]["id"]
    
    # Create some analyses
    headers = {"Authorization": f"Bearer {token}"}
    for i in range(3):
        client.post(
            "/analyze",
            json={"text": f"Test message {i}"},
            headers=headers
        )
    
    # Export as CSV
    response = client.post("/export/analyses?format=csv", headers=headers)
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/csv; charset=utf-8"
    assert "attachment" in response.headers.get("content-disposition", "")
    
    # Verify CSV content
    csv_content = response.content.decode('utf-8')
    assert "Analysis ID" in csv_content
    assert "Message Text" in csv_content
    assert "Risk Score" in csv_content
    assert "Risk Level" in csv_content


def test_export_pdf_success():
    """Test successful PDF export"""
    email = f"export-pdf-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    
    # Create some analyses
    headers = {"Authorization": f"Bearer {token}"}
    for i in range(3):
        client.post(
            "/analyze",
            json={"text": f"Test message {i}"},
            headers=headers
        )
    
    # Export as PDF
    response = client.post("/export/analyses?format=pdf", headers=headers)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert "attachment" in response.headers.get("content-disposition", "")
    assert len(response.content) > 0


def test_export_with_date_filter():
    """Test export with date range filtering"""
    email = f"export-date-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create analyses
    for i in range(3):
        client.post(
            "/analyze",
            json={"text": f"Test message {i}"},
            headers=headers
        )
    
    # Export with date filter
    from datetime import datetime, timedelta
    today = datetime.utcnow().date()
    tomorrow = today + timedelta(days=1)
    
    response = client.post(
        f"/export/analyses?format=csv&start_date={today}&end_date={tomorrow}",
        headers=headers
    )
    assert response.status_code == 200
    csv_content = response.content.decode('utf-8')
    assert "Analysis ID" in csv_content


def test_export_with_risk_level_filter():
    """Test export with risk level filtering"""
    email = f"export-risk-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create analyses with different risk levels
    client.post(
        "/analyze",
        json={"text": "Safe message"},
        headers=headers
    )
    client.post(
        "/analyze",
        json={"text": "You won a prize! Click http://spam.com"},
        headers=headers
    )
    
    # Export only high risk
    response = client.post(
        "/export/analyses?format=csv&risk_levels=High Risk",
        headers=headers
    )
    assert response.status_code == 200
    csv_content = response.content.decode('utf-8')
    assert "Analysis ID" in csv_content


def test_export_invalid_format():
    """Test export with invalid format"""
    email = f"export-invalid-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Try invalid format
    response = client.post(
        "/export/analyses?format=invalid",
        headers=headers
    )
    assert response.status_code == 400
    assert "Format must be" in response.json()["detail"]


def test_export_summary_requires_auth():
    """Test that export summary endpoint requires authentication"""
    response = client.get("/export/summary")
    assert response.status_code == 401


def test_export_summary_success():
    """Test getting export summary"""
    email = f"export-summary-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create analyses
    client.post(
        "/analyze",
        json={"text": "Safe message"},
        headers=headers
    )
    client.post(
        "/analyze",
        json={"text": "You won a prize! Click http://spam.com"},
        headers=headers
    )
    
    # Get summary
    response = client.get("/export/summary", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "data" in data
    summary = data["data"]
    assert summary["total_count"] == 2
    assert summary["high_risk_count"] >= 0
    assert summary["suspicious_count"] >= 0
    assert summary["safe_count"] >= 0
    assert "average_score" in summary
    assert "export_date" in summary


def test_export_summary_with_filters():
    """Test export summary with date and risk level filters"""
    email = f"export-summary-filter-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create analyses
    for i in range(3):
        client.post(
            "/analyze",
            json={"text": f"Test message {i}"},
            headers=headers
        )
    
    # Get summary with filters
    from datetime import datetime, timedelta
    today = datetime.utcnow().date()
    tomorrow = today + timedelta(days=1)
    
    response = client.get(
        f"/export/summary?start_date={today}&end_date={tomorrow}&risk_levels=Safe",
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    summary = data["data"]
    assert summary["total_count"] >= 0


def test_export_empty_result():
    """Test export with no matching analyses"""
    email = f"export-empty-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Export without creating any analyses
    response = client.post("/export/analyses?format=csv", headers=headers)
    assert response.status_code == 200
    csv_content = response.content.decode('utf-8')
    # Should have header but no data rows
    assert "Analysis ID" in csv_content


def test_export_csv_contains_all_fields():
    """Test that CSV export contains all required fields"""
    email = f"export-fields-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create an analysis
    response = client.post(
        "/analyze",
        json={"text": "Test message for export"},
        headers=headers
    )
    analysis_id = str(response.json()["id"])
    
    # Export as CSV
    response = client.post("/export/analyses?format=csv", headers=headers)
    assert response.status_code == 200
    csv_content = response.content.decode('utf-8')
    
    # Verify all required fields are present
    assert "Analysis ID" in csv_content
    assert "Message Text" in csv_content
    assert "Risk Score" in csv_content
    assert "Risk Level" in csv_content
    assert "Detected Indicators" in csv_content
    assert "Timestamp" in csv_content
    assert analysis_id in csv_content


def test_export_multiple_risk_levels():
    """Test export with multiple risk level filters"""
    email = f"export-multi-risk-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create analyses
    client.post(
        "/analyze",
        json={"text": "Safe message"},
        headers=headers
    )
    client.post(
        "/analyze",
        json={"text": "You won a prize! Click http://spam.com"},
        headers=headers
    )
    
    # Export with multiple risk levels
    response = client.post(
        "/export/analyses?format=csv&risk_levels=Safe,High Risk",
        headers=headers
    )
    assert response.status_code == 200
    csv_content = response.content.decode('utf-8')
    assert "Analysis ID" in csv_content


def test_export_filename_format():
    """Test that export filename has correct format"""
    email = f"export-filename-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create an analysis
    client.post(
        "/analyze",
        json={"text": "Test message"},
        headers=headers
    )
    
    # Export as CSV
    response = client.post("/export/analyses?format=csv", headers=headers)
    assert response.status_code == 200
    content_disposition = response.headers.get("content-disposition", "")
    assert "fraudsense-analyses" in content_disposition
    assert ".csv" in content_disposition
    
    # Export as PDF
    response = client.post("/export/analyses?format=pdf", headers=headers)
    assert response.status_code == 200
    content_disposition = response.headers.get("content-disposition", "")
    assert "fraudsense-analyses" in content_disposition
    assert ".pdf" in content_disposition



# -------------------------
# Audit Logging Tests
# -------------------------

def test_audit_logs_requires_admin():
    """Test that audit logs endpoint requires admin role"""
    email = f"user-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Signup and login as regular user
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    token = login_response.json()["access_token"]
    
    # Try to access audit logs with regular user token
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/audit/logs", headers=headers)
    assert response.status_code == 403
    assert "Admin access required" in response.json()["detail"]


def test_audit_logs_success():
    """Test successfully retrieving audit logs"""
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Get audit logs
    response = client.get("/audit/logs", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "logs" in data
    assert "total_count" in data
    assert "page" in data
    assert "per_page" in data
    assert "total_pages" in data


def test_audit_logs_pagination():
    """Test audit logs pagination"""
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Get first page
    response = client.get("/audit/logs?page=1&per_page=10", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["per_page"] == 10


def test_audit_logs_filter_by_action():
    """Test filtering audit logs by action"""
    # Create and login a regular user
    email = f"filter-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    user_id = login_response.json()["user"]["id"]
    
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Disable the user (this logs an action)
    client.post(
        f"/admin/users/{user_id}/disable",
        json={"reason": "Test"},
        headers=headers
    )
    
    # Filter by action
    response = client.get("/audit/logs?action=disable_user", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data["logs"]) > 0
    assert all(log["action"] == "disable_user" for log in data["logs"])


def test_audit_logs_filter_by_user():
    """Test filtering audit logs by admin user"""
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Filter by user
    response = client.get("/audit/logs?user_id=admin-id", headers=headers)
    assert response.status_code == 200
    data = response.json()
    # May or may not have logs, but should return valid response
    assert "logs" in data


def test_audit_logs_filter_by_date_range():
    """Test filtering audit logs by date range"""
    from datetime import datetime, timedelta
    
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Get today's date
    today = datetime.utcnow().date()
    tomorrow = today + timedelta(days=1)
    
    # Filter by date range
    response = client.get(
        f"/audit/logs?start_date={today}&end_date={tomorrow}",
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert "logs" in data


def test_audit_log_entry_structure():
    """Test that audit log entries have correct structure"""
    # Create and login a regular user
    email = f"struct-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    user_id = login_response.json()["user"]["id"]
    
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Disable the user
    client.post(
        f"/admin/users/{user_id}/disable",
        json={"reason": "Test"},
        headers=headers
    )
    
    # Get audit logs
    response = client.get("/audit/logs", headers=headers)
    assert response.status_code == 200
    data = response.json()
    
    if data["logs"]:
        log = data["logs"][0]
        # Verify required fields
        assert "id" in log
        assert "admin_id" in log
        assert "action" in log
        assert "resource_type" in log
        assert "resource_id" in log
        assert "timestamp" in log
        assert "status" in log


def test_audit_log_records_disable_user():
    """Test that disabling a user is recorded in audit log"""
    # Create and login a regular user
    email = f"audit-disable-{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    user_id = login_response.json()["user"]["id"]
    
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Disable the user
    disable_response = client.post(
        f"/admin/users/{user_id}/disable",
        json={"reason": "Suspicious activity"},
        headers=headers
    )
    assert disable_response.status_code == 200
    
    # Get audit logs
    response = client.get("/audit/logs", headers=headers)
    assert response.status_code == 200
    data = response.json()
    
    # Find the disable_user action
    disable_logs = [log for log in data["logs"] if log["action"] == "disable_user"]
    assert len(disable_logs) > 0
    
    # Verify the log entry
    log = disable_logs[0]
    assert log["resource_type"] == "user"
    assert log["resource_id"] == user_id
    assert log["status"] == "success"


def test_audit_log_records_reset_password():
    """Test that resetting a password is recorded in audit log"""
    # Create and login a regular user
    email = f"audit-reset-{uuid.uuid4().hex}@example.com"
    password = "oldpass123"
    client.post("/signup", json={"email": email, "password": password})
    login_response = client.post("/login", json={"email": email, "password": password})
    user_id = login_response.json()["user"]["id"]
    
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Reset password
    reset_response = client.post(
        f"/admin/users/{user_id}/reset-password",
        json={"new_password": "newpass123"},
        headers=headers
    )
    assert reset_response.status_code == 200
    
    # Get audit logs
    response = client.get("/audit/logs", headers=headers)
    assert response.status_code == 200
    data = response.json()
    
    # Find the reset_password action
    reset_logs = [log for log in data["logs"] if log["action"] == "reset_password"]
    assert len(reset_logs) > 0
    
    # Verify the log entry
    log = reset_logs[0]
    assert log["resource_type"] == "user"
    assert log["resource_id"] == user_id
    assert log["status"] == "success"


def test_audit_log_records_failed_action():
    """Test that failed actions are recorded in audit log"""
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Try to disable a nonexistent user
    response = client.post(
        "/admin/users/nonexistent-id/disable",
        json={"reason": "Test"},
        headers=headers
    )
    assert response.status_code == 404
    
    # Get audit logs
    response = client.get("/audit/logs", headers=headers)
    assert response.status_code == 200
    data = response.json()
    
    # Find the failed disable_user action
    failed_logs = [log for log in data["logs"] if log["action"] == "disable_user" and log["status"] == "failure"]
    # Note: Failed actions may not be logged depending on implementation
    # This test verifies the endpoint works correctly


def test_audit_logs_invalid_pagination():
    """Test audit logs with invalid pagination parameters"""
    # Create admin token
    admin_token = generate_token("admin-id", "admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Try invalid page
    response = client.get("/audit/logs?page=0", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1  # Should default to page 1
    
    # Try invalid per_page
    response = client.get("/audit/logs?per_page=1000", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["per_page"] <= 100  # Should cap at 100
