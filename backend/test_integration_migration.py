"""
Integration tests for JWT migration, rate limiting, notifications, and admin dashboard.
Tests the complete flow of new features working together.
"""
import pytest
from fastapi.testclient import TestClient
import uuid
import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(__file__))

from main import app
from database import init_db
from jwt_utils import generate_token
from migrate_to_jwt import migrate_users_to_jwt, verify_migration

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


class TestJWTMigration:
    """Test JWT migration functionality"""
    
    def test_migration_script_creates_log(self):
        """Test that migration script creates migration log table"""
        # Create a test user first
        email = f"migrate-{uuid.uuid4().hex}@example.com"
        password = "testpass123"
        client.post("/signup", json={"email": email, "password": password})
        
        # Run migration
        success = migrate_users_to_jwt()
        assert success is True
        
        # Verify migration log exists
        import sqlite3
        db_path = os.path.join(os.path.dirname(__file__), "fraud.db")
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM jwt_migration_log")
        count = c.fetchone()[0]
        conn.close()
        
        assert count >= 1
    
    def test_migration_verifies_successfully(self):
        """Test that migration verification works"""
        # Create test users
        for i in range(3):
            email = f"verify-{i}-{uuid.uuid4().hex}@example.com"
            password = "testpass123"
            client.post("/signup", json={"email": email, "password": password})
        
        # Run migration
        migrate_users_to_jwt()
        
        # Verify migration
        success = verify_migration()
        assert success is True


class TestJWTWithRateLimiting:
    """Test JWT authentication working with rate limiting"""
    
    def test_jwt_token_works_with_rate_limit(self):
        """Test that JWT tokens work correctly with rate limiting"""
        email = f"jwt-rate-{uuid.uuid4().hex}@example.com"
        password = "testpass123"
        
        # Signup and login
        client.post("/signup", json={"email": email, "password": password})
        login_response = client.post("/login", json={"email": email, "password": password})
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Make multiple requests (should work within rate limit)
        for i in range(5):
            response = client.post(
                "/analyze",
                json={"text": f"Test message {i}"},
                headers=headers
            )
            assert response.status_code == 200
    
    def test_rate_limit_headers_present(self):
        """Test that rate limit headers are included in responses"""
        email = f"rate-headers-{uuid.uuid4().hex}@example.com"
        password = "testpass123"
        
        # Signup and login
        client.post("/signup", json={"email": email, "password": password})
        login_response = client.post("/login", json={"email": email, "password": password})
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Make request
        response = client.post(
            "/analyze",
            json={"text": "Test message"},
            headers=headers
        )
        assert response.status_code == 200
        
        # Check for rate limit headers
        assert "x-ratelimit-limit" in response.headers or "RateLimit-Limit" in response.headers


class TestNotificationsWithAnalysis:
    """Test notification system working with fraud analysis"""
    
    def test_high_risk_analysis_triggers_notification_preference_check(self):
        """Test that high-risk analysis checks notification preferences"""
        email = f"notif-analysis-{uuid.uuid4().hex}@example.com"
        password = "testpass123"
        
        # Signup and login
        client.post("/signup", json={"email": email, "password": password})
        login_response = client.post("/login", json={"email": email, "password": password})
        token = login_response.json()["access_token"]
        user_id = login_response.json()["user"]["id"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Verify notification preferences exist
        response = client.get("/notifications/preferences", headers=headers)
        assert response.status_code == 200
        prefs = response.json()
        assert "email_enabled" in prefs
        assert "high_risk_alerts" in prefs
        
        # Analyze high-risk message
        response = client.post(
            "/analyze",
            json={"text": "You won a prize! Click http://malicious.com to claim now!"},
            headers=headers
        )
        assert response.status_code == 200
        assert response.json()["risk_level"] == "High Risk"
    
    def test_notification_preferences_persist_across_sessions(self):
        """Test that notification preferences persist across login sessions"""
        email = f"notif-persist-{uuid.uuid4().hex}@example.com"
        password = "testpass123"
        
        # Signup and login
        client.post("/signup", json={"email": email, "password": password})
        login_response = client.post("/login", json={"email": email, "password": password})
        token1 = login_response.json()["access_token"]
        headers1 = {"Authorization": f"Bearer {token1}"}
        
        # Update preferences
        client.put(
            "/notifications/preferences",
            json={"email_enabled": False, "high_risk_alerts": True, "daily_digest": True},
            headers=headers1
        )
        
        # Logout and login again
        client.post("/auth/logout", json={"token": token1})
        login_response = client.post("/login", json={"email": email, "password": password})
        token2 = login_response.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}
        
        # Verify preferences are still there
        response = client.get("/notifications/preferences", headers=headers2)
        assert response.status_code == 200
        prefs = response.json()
        assert prefs["email_enabled"] is False
        assert prefs["daily_digest"] is True


class TestAdminDashboardAccess:
    """Test admin dashboard access control"""
    
    def test_regular_user_cannot_access_admin_dashboard(self):
        """Test that regular users cannot access admin dashboard"""
        email = f"user-{uuid.uuid4().hex}@example.com"
        password = "testpass123"
        
        # Signup and login as regular user
        client.post("/signup", json={"email": email, "password": password})
        login_response = client.post("/login", json={"email": email, "password": password})
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to access admin dashboard
        response = client.get("/admin/dashboard", headers=headers)
        assert response.status_code == 403
        assert "Admin access required" in response.json()["detail"]
    
    def test_admin_can_access_dashboard(self):
        """Test that admin users can access admin dashboard"""
        # Create admin token
        admin_token = generate_token("admin-id", "admin@example.com", role="admin")
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Access admin dashboard
        response = client.get("/admin/dashboard", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "system_stats" in data
        assert "system_health" in data
    
    def test_admin_can_list_users(self):
        """Test that admin can list all users"""
        # Create some users
        for i in range(3):
            email = f"list-user-{i}-{uuid.uuid4().hex}@example.com"
            password = "testpass123"
            client.post("/signup", json={"email": email, "password": password})
        
        # Create admin token
        admin_token = generate_token("admin-id", "admin@example.com", role="admin")
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # List users
        response = client.get("/admin/users", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "users" in data
        assert data["total_count"] >= 3
        assert len(data["users"]) > 0
    
    def test_admin_can_get_user_details(self):
        """Test that admin can get detailed user information"""
        # Create a user
        email = f"detail-user-{uuid.uuid4().hex}@example.com"
        password = "testpass123"
        client.post("/signup", json={"email": email, "password": password})
        login_response = client.post("/login", json={"email": email, "password": password})
        user_id = login_response.json()["user"]["id"]
        token = login_response.json()["access_token"]
        headers_user = {"Authorization": f"Bearer {token}"}
        
        # Create some analyses
        for i in range(2):
            client.post(
                "/analyze",
                json={"text": f"Test message {i}"},
                headers=headers_user
            )
        
        # Create admin token
        admin_token = generate_token("admin-id", "admin@example.com", role="admin")
        headers_admin = {"Authorization": f"Bearer {admin_token}"}
        
        # Get user details
        response = client.get(f"/admin/users/{user_id}", headers=headers_admin)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == user_id
        assert data["email"] == email
        assert data["analysis_count"] >= 2


class TestAuditLogging:
    """Test audit logging of admin actions"""
    
    def test_admin_actions_are_logged(self):
        """Test that admin actions are recorded in audit log"""
        # Create a user
        email = f"audit-user-{uuid.uuid4().hex}@example.com"
        password = "testpass123"
        client.post("/signup", json={"email": email, "password": password})
        login_response = client.post("/login", json={"email": email, "password": password})
        user_id = login_response.json()["user"]["id"]
        
        # Create admin token
        admin_token = generate_token("admin-id", "admin@example.com", role="admin")
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Perform admin action
        response = client.post(
            f"/admin/users/{user_id}/disable",
            json={"reason": "Test audit logging"},
            headers=headers
        )
        assert response.status_code == 200
        
        # Verify audit log entry
        import sqlite3
        db_path = os.path.join(os.path.dirname(__file__), "fraud.db")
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
    
    def test_admin_can_view_audit_logs(self):
        """Test that admin can view audit logs"""
        # Create admin token
        admin_token = generate_token("admin-id", "admin@example.com", role="admin")
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # View audit logs
        response = client.get("/audit/logs", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "logs" in data
        assert "total_count" in data
        assert "page" in data


class TestCompleteIntegrationFlow:
    """Test complete integration of all new features"""
    
    def test_full_jwt_to_export_flow(self):
        """Test complete flow from JWT login to data export"""
        email = f"full-flow-{uuid.uuid4().hex}@example.com"
        password = "testpass123"
        
        # 1. Signup
        response = client.post("/signup", json={"email": email, "password": password})
        assert response.status_code == 200
        
        # 2. Login with JWT
        response = client.post("/login", json={"email": email, "password": password})
        assert response.status_code == 200
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 3. Check notification preferences
        response = client.get("/notifications/preferences", headers=headers)
        assert response.status_code == 200
        
        # 4. Update notification preferences
        response = client.put(
            "/notifications/preferences",
            json={"email_enabled": True, "high_risk_alerts": True, "daily_digest": False},
            headers=headers
        )
        assert response.status_code == 200
        
        # 5. Analyze messages
        for i in range(3):
            response = client.post(
                "/analyze",
                json={"text": f"Test message {i}"},
                headers=headers
            )
            assert response.status_code == 200
        
        # 6. Get analytics trends
        today = datetime.utcnow().date()
        tomorrow = today + timedelta(days=1)
        response = client.get(
            f"/analytics/trends?start_date={today}&end_date={tomorrow}",
            headers=headers
        )
        assert response.status_code == 200
        
        # 7. Export data as CSV
        response = client.post(
            "/export/analyses?format=csv",
            headers=headers
        )
        assert response.status_code == 200
        assert response.headers["content-type"] == "text/csv; charset=utf-8"
        
        # 8. Logout
        response = client.post("/auth/logout", json={"token": token})
        assert response.status_code == 200
        
        # 9. Verify token is invalidated
        response = client.post(
            "/analyze",
            json={"text": "Test"},
            headers=headers
        )
        assert response.status_code == 401
    
    def test_admin_complete_workflow(self):
        """Test complete admin workflow"""
        # Create regular user
        email = f"admin-flow-{uuid.uuid4().hex}@example.com"
        password = "testpass123"
        client.post("/signup", json={"email": email, "password": password})
        login_response = client.post("/login", json={"email": email, "password": password})
        user_id = login_response.json()["user"]["id"]
        user_token = login_response.json()["access_token"]
        user_headers = {"Authorization": f"Bearer {user_token}"}
        
        # User creates analyses
        for i in range(2):
            client.post(
                "/analyze",
                json={"text": f"Test message {i}"},
                headers=user_headers
            )
        
        # Create admin token
        admin_token = generate_token("admin-id", "admin@example.com", role="admin")
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Admin views dashboard
        response = client.get("/admin/dashboard", headers=admin_headers)
        assert response.status_code == 200
        
        # Admin lists users
        response = client.get("/admin/users", headers=admin_headers)
        assert response.status_code == 200
        assert response.json()["total_count"] >= 1
        
        # Admin views user details
        response = client.get(f"/admin/users/{user_id}", headers=admin_headers)
        assert response.status_code == 200
        assert response.json()["analysis_count"] >= 2
        
        # Admin disables user
        response = client.post(
            f"/admin/users/{user_id}/disable",
            json={"reason": "Suspicious activity"},
            headers=admin_headers
        )
        assert response.status_code == 200
        
        # Admin views audit logs
        response = client.get("/audit/logs", headers=admin_headers)
        assert response.status_code == 200
        assert response.json()["total_count"] >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
