"""
Simple tests for database optimization features without pytest
"""
import sys
import os
import time

sys.path.insert(0, os.path.dirname(__file__))

from connection_pool import ConnectionPool, PooledConnection
from query_cache import QueryCache, get_analytics_cache
from database import (
    init_db, create_user, verify_user, store_analysis,
    get_system_stats, get_fraud_trends, get_threat_analysis,
    verify_index_effectiveness, get_database_statistics
)


def test_connection_pool():
    """Test connection pooling"""
    print("\n=== Testing Connection Pooling ===")
    
    pool = ConnectionPool(min_size=2, max_size=5)
    print(f"✓ Pool initialized with min_size=2, max_size=5")
    
    conn = pool.acquire(timeout=5)
    print(f"✓ Connection acquired from pool")
    
    stats = pool.get_stats()
    print(f"✓ Pool stats: {stats}")
    assert stats["current_active"] == 1
    
    pool.release(conn)
    print(f"✓ Connection released back to pool")
    
    assert pool.health_check()
    print(f"✓ Pool health check passed")
    
    pool.close_all()
    print(f"✓ All connections closed")


def test_query_cache():
    """Test query caching"""
    print("\n=== Testing Query Caching ===")
    
    cache = QueryCache(default_ttl=300)
    print(f"✓ Cache initialized with TTL=300")
    
    query = "SELECT * FROM users WHERE id = ?"
    params = ("user-123",)
    result = {"id": "user-123", "email": "test@example.com"}
    
    cache.set(query, result, params)
    print(f"✓ Result cached")
    
    cached = cache.get(query, params)
    assert cached == result
    print(f"✓ Result retrieved from cache")
    
    stats = cache.get_stats()
    print(f"✓ Cache stats: hits={stats['hits']}, misses={stats['misses']}, hit_rate={stats['hit_rate']}%")
    
    cache.invalidate(query, params)
    print(f"✓ Cache entry invalidated")
    
    assert cache.get(query, params) is None
    print(f"✓ Invalidated entry no longer in cache")


def test_database_indexes():
    """Test database indexes"""
    print("\n=== Testing Database Indexes ===")
    
    init_db()
    print(f"✓ Database initialized")
    
    stats = get_database_statistics()
    print(f"✓ Database statistics retrieved")
    print(f"  - Tables: {list(stats['tables'].keys())}")
    print(f"  - Number of indexes: {len(stats['indexes'])}")
    print(f"  - Total size: {stats['total_size_bytes']} bytes")
    
    assert len(stats["indexes"]) > 0
    print(f"✓ Indexes created successfully")
    
    results = verify_index_effectiveness()
    print(f"✓ Index effectiveness verified")
    print(f"  - Indexes verified: {len(results['indexes_verified'])}")


def test_pagination():
    """Test pagination"""
    print("\n=== Testing Pagination ===")
    
    # Clean up database
    import os
    if os.path.exists("fraud.db"):
        os.remove("fraud.db")
    
    init_db()
    
    # Create test users
    for i in range(5):
        create_user(f"user{i}@example.com", "password123")
    print(f"✓ Created 5 test users")
    
    from database import get_all_users
    
    # Get first page
    users_page1, total = get_all_users(page=1, per_page=2)
    assert len(users_page1) == 2
    assert total >= 5
    print(f"✓ Page 1: {len(users_page1)} users (total: {total})")
    
    # Get second page
    users_page2, total = get_all_users(page=2, per_page=2)
    assert len(users_page2) == 2
    print(f"✓ Page 2: {len(users_page2)} users")
    
    # Get third page (partial)
    users_page3, total = get_all_users(page=3, per_page=2)
    assert len(users_page3) >= 1
    print(f"✓ Page 3: {len(users_page3)} users (partial page)")


def test_integration():
    """Test all features working together"""
    print("\n=== Testing Integration ===")
    
    # Clean up database
    import os
    if os.path.exists("fraud.db"):
        os.remove("fraud.db")
    
    init_db()
    
    # Create user
    email = f"integration-test-{os.urandom(4).hex()}@example.com"
    created = create_user(email, "password123")
    assert created, f"Failed to create user {email}"
    print(f"✓ User created")
    
    # Verify user (uses connection pool)
    result = verify_user(email, "password123")
    assert result is not None
    user_id, email_result = result
    print(f"✓ User verified (uses connection pool)")
    
    # Store analyses
    for i in range(3):
        store_analysis(
            text=f"Test message {i}",
            score=50 + i * 10,
            level="Suspicious" if i % 2 == 0 else "Safe",
            reasons=["Test reason"],
            user_id=user_id
        )
    print(f"✓ Stored 3 analyses")
    
    # Get system stats (uses connection pool)
    stats = get_system_stats()
    assert stats["total_users"] >= 1
    assert stats["total_analyses"] >= 3
    print(f"✓ System stats retrieved: {stats['total_users']} users, {stats['total_analyses']} analyses")
    
    # Get fraud trends (uses caching)
    from datetime import datetime, timedelta
    today = datetime.utcnow().date()
    tomorrow = today + timedelta(days=1)
    
    trends1 = get_fraud_trends(str(today), str(tomorrow))
    print(f"✓ Fraud trends retrieved: {len(trends1)} data points")
    
    # Get trends again (should use cache)
    cache = get_analytics_cache()
    cached_trends = cache.get_trends(str(today), str(tomorrow))
    assert cached_trends == trends1
    print(f"✓ Trends retrieved from cache on second call")


def main():
    """Run all tests"""
    print("=" * 60)
    print("Database Optimization Tests")
    print("=" * 60)
    
    try:
        test_connection_pool()
        test_query_cache()
        test_database_indexes()
        test_pagination()
        test_integration()
        
        print("\n" + "=" * 60)
        print("✓ All tests passed!")
        print("=" * 60)
        return 0
    except Exception as e:
        print(f"\n✗ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
