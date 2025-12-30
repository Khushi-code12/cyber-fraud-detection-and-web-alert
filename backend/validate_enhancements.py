#!/usr/bin/env python
"""
Validation script for FraudSense Enhancements
Checks that all enhancement files and functions exist
"""
import os
import sys

print("=" * 80)
print("VALIDATING FRAUDSENSE ENHANCEMENTS")
print("=" * 80)

backend_dir = os.path.dirname(__file__)
files_to_check = {
    "JWT Authentication": [
        "jwt_utils.py",
        "auth_middleware.py",
        "migrate_to_jwt.py"
    ],
    "Rate Limiting": [
        "rate_limiter.py",
    ],
    "Admin Dashboard": [
        "main.py",  # Contains admin endpoints
    ],
    "Email Notifications": [
        "email_service.py",
        "digest_service.py",
    ],
    "Analytics & Reporting": [
        "report_service.py",
    ],
    "Data Export": [
        "export_service.py",
    ],
    "Audit Logging": [
        "audit_middleware.py",
    ],
    "Performance Monitoring": [
        "performance_monitor.py",
        "performance_middleware.py",
        "performance_alerting.py",
    ],
    "Enhanced Detection": [
        "detector.py",
    ],
    "Database Optimization": [
        "connection_pool.py",
        "query_cache.py",
        "database.py",
    ]
}

all_passed = True

for enhancement, files in files_to_check.items():
    print(f"\n{enhancement}:")
    for file in files:
        file_path = os.path.join(backend_dir, file)
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            print(f"  ✓ {file} ({file_size} bytes)")
        else:
            print(f"  ✗ {file} - NOT FOUND")
            all_passed = False

# Check database schema
print(f"\nDatabase Schema:")
db_path = os.path.join(backend_dir, "fraud.db")
if os.path.exists(db_path):
    import sqlite3
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        
        # Get all tables
        c.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = c.fetchall()
        
        expected_tables = [
            "users",
            "analyses",
            "token_blacklist",
            "rate_limit_logs",
            "audit_logs",
            "notification_preferences",
            "performance_metrics"
        ]
        
        optional_tables = [
            "jwt_migration_log"  # Created when migration runs
        ]
        
        for table in expected_tables:
            table_exists = any(t[0] == table for t in tables)
            if table_exists:
                print(f"  ✓ {table} table")
            else:
                print(f"  ✗ {table} table - NOT FOUND")
                all_passed = False
        
        for table in optional_tables:
            table_exists = any(t[0] == table for t in tables)
            if table_exists:
                print(f"  ✓ {table} table (optional)")
            else:
                print(f"  ℹ {table} table (created on migration)")
        
        # Check indexes
        c.execute("SELECT name FROM sqlite_master WHERE type='index'")
        indexes = c.fetchall()
        print(f"  ✓ {len(indexes)} indexes created")
        
        conn.close()
    except Exception as e:
        print(f"  ✗ Error checking database: {e}")
        all_passed = False
else:
    print(f"  ℹ Database not yet initialized (will be created on first run)")

# Check test files
print(f"\nTest Files:")
test_files = [
    "test_rate_limit_logic.py",
    "test_audit_logging.py",
    "test_enhanced_detection.py",
    "test_database_optimization.py",
    "test_integration_migration.py",
    "test_optimization_simple.py",
    "tests/test_api.py",
]

for test_file in test_files:
    file_path = os.path.join(backend_dir, test_file)
    if os.path.exists(file_path):
        file_size = os.path.getsize(file_path)
        print(f"  ✓ {test_file} ({file_size} bytes)")
    else:
        print(f"  ℹ {test_file} - optional")

# Check main.py for endpoints
print(f"\nAPI Endpoints:")
main_path = os.path.join(backend_dir, "main.py")
if os.path.exists(main_path):
    with open(main_path, 'r') as f:
        content = f.read()
        
    endpoints = {
        "JWT Login": "@app.post(\"/login\"",
        "JWT Refresh": "@app.post(\"/auth/refresh\"",
        "JWT Logout": "@app.post(\"/auth/logout\"",
        "Analyze": "@app.post(\"/analyze\"",
        "Admin Dashboard": "@app.get(\"/admin/dashboard\"",
        "Admin Users": "@app.get(\"/admin/users\"",
        "Admin User Details": "@app.get(\"/admin/users/{user_id}\"",
        "Disable User": "@app.post(\"/admin/users/{user_id}/disable\"",
        "Reset Password": "@app.post(\"/admin/users/{user_id}/reset-password\"",
        "Notifications Preferences": "@app.get(\"/notifications/preferences\"",
        "Update Preferences": "@app.put(\"/notifications/preferences\"",
        "Analytics Trends": "@app.get(\"/analytics/trends\"",
        "Analytics Threats": "@app.get(\"/analytics/threats\"",
        "Export Analyses": "@app.post(\"/export/analyses\"",
        "Export Summary": "@app.get(\"/export/summary\"",
        "Audit Logs": "@app.get(\"/audit/logs\"",
        "Performance Metrics": "@app.get(\"/monitoring/metrics\"",
    }
    
    for endpoint_name, endpoint_code in endpoints.items():
        if endpoint_code in content:
            print(f"  ✓ {endpoint_name}")
        else:
            print(f"  ✗ {endpoint_name} - NOT FOUND")
            all_passed = False

# Summary
print("\n" + "=" * 80)
if all_passed:
    print("✅ ALL ENHANCEMENTS VALIDATED SUCCESSFULLY!")
    print("\nStatus: READY FOR TESTING")
else:
    print("⚠️  SOME VALIDATIONS FAILED")
    print("\nPlease review the missing items above")
    sys.exit(1)

print("=" * 80)
