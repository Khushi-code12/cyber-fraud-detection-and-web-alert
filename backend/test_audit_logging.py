#!/usr/bin/env python
"""
Simple test script to verify audit logging functionality
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import init_db, log_audit_action, get_audit_logs
from datetime import datetime

# Initialize database
init_db()

# Test 1: Log an action
print("Test 1: Logging an audit action...")
success = log_audit_action(
    admin_id="admin-123",
    action="disable_user",
    resource_type="user",
    resource_id="user-456",
    status="success",
    details={"reason": "Suspicious activity"},
    ip_address="192.168.1.1"
)
print(f"  Result: {'PASS' if success else 'FAIL'}")

# Test 2: Log a failed action
print("\nTest 2: Logging a failed action...")
success = log_audit_action(
    admin_id="admin-123",
    action="reset_password",
    resource_type="user",
    resource_id="nonexistent-user",
    status="failure",
    details={"error": "User not found"},
    ip_address="192.168.1.2"
)
print(f"  Result: {'PASS' if success else 'FAIL'}")

# Test 3: Retrieve audit logs
print("\nTest 3: Retrieving audit logs...")
logs, total_count = get_audit_logs(page=1, per_page=20)
print(f"  Total logs: {total_count}")
print(f"  Retrieved: {len(logs)}")
print(f"  Result: {'PASS' if len(logs) > 0 else 'FAIL'}")

# Test 4: Filter by action
print("\nTest 4: Filtering by action...")
logs, total_count = get_audit_logs(action="disable_user", page=1, per_page=20)
print(f"  Total matching: {total_count}")
print(f"  Retrieved: {len(logs)}")
print(f"  Result: {'PASS' if len(logs) > 0 else 'FAIL'}")

# Test 5: Filter by user
print("\nTest 5: Filtering by user...")
logs, total_count = get_audit_logs(user_id="admin-123", page=1, per_page=20)
print(f"  Total matching: {total_count}")
print(f"  Retrieved: {len(logs)}")
print(f"  Result: {'PASS' if len(logs) > 0 else 'FAIL'}")

# Test 6: Pagination
print("\nTest 6: Testing pagination...")
logs, total_count = get_audit_logs(page=1, per_page=1)
print(f"  Page 1 items: {len(logs)}")
print(f"  Result: {'PASS' if len(logs) == 1 else 'FAIL'}")

# Test 7: Verify log structure
print("\nTest 7: Verifying log structure...")
logs, _ = get_audit_logs(page=1, per_page=1)
if logs:
    log = logs[0]
    required_fields = ['id', 'admin_id', 'action', 'resource_type', 'resource_id', 'timestamp', 'status']
    has_all_fields = all(field in log for field in required_fields)
    print(f"  Has all required fields: {has_all_fields}")
    print(f"  Result: {'PASS' if has_all_fields else 'FAIL'}")
else:
    print("  Result: FAIL (no logs found)")

print("\n✓ All audit logging tests completed!")
