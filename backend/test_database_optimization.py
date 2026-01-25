"""
Tests for database optimization features (indexes, connection pooling, caching, pagination)
"""
import pytest
import sys
import os
import time

sys.path.insert(0, os.path.dirname(__file__))

from connection_pool import ConnectionPool, get_pool, PooledConnection
from query_cache import QueryCache, get_cache, get_analytics_cache
from database import (
    init_db, create_user, verify_user, store_analysis,
    get_system_stats, get_fraud_trends, get_threat_analysis,
    verify_index_effectiveness, get_database_statistics
)


class TestConnectionPooling:
    """Test connection pooling functionality"""
    
    def test_pool_initialization(self):
        """Test that connection pool initializes correctly"""
        pool = ConnectionPool(min_size=2, max_size=5)
        assert pool.min_size == 2
        assert pool.max_size == 5
        assert pool.pool.qsize() == 2  # Should have min_size connections
        pool.close_all()
    
    def test_acquire_connection(self):
        """Test acquiring connection from pool"""
        pool = ConnectionPool(min_size=1, max_size=3)
        conn = pool.acquire(timeout=5)
        assert conn is not None
        pool.release(conn)
        pool.close_all()
    
    def test_connection_pool_stats(self):
        """Test connection pool statistics"""
        pool = ConnectionPool(min_size=1, max_size=3)
        conn = pool.acquire(timeout=5)
        stats = pool.get_stats()
        assert stats["current_active"] == 1
        assert stats["total_acquired"] == 1
        pool.release(conn)
        assert pool.get_stats()["current_active"] == 0
        pool.close_all()
    
    def test_pooled_connection_context_manager(self):
        """Test PooledConnection context manager"""
        with PooledConnection() as conn:
            assert conn is not None
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            assert result[0] == 1
    
    def test_pool_health_check(self):
        """Test pool health check"""
        pool = ConnectionPool(min_size=1, max_size=3)
        assert pool.health_check() is True
        pool.close_all()


class TestQueryCaching:
    """Test query caching functionality"""
    
    def test_cache_initialization(self):
        """Test that query cache initializes correctly"""
        cache = QueryCache(default_ttl=300)
        assert cache.default_ttl == 300
        stats = cache.get_stats()
        assert stats["hits"] == 0
        assert stats["misses"] == 0
    
    def test_cache_set_and_get(self):
        """Test setting and getting cache values"""
        cache = QueryCache()
        query = "SELECT * FROM users WHERE id = ?"
        params = ("user-123",)
        result = {"id": "user-123", "email": "test@example.com"}
        
        cache.set(query, result, params)
        cached = cache.get(query, params)
        assert cached == result
    
    def test_cache_miss(self):
        """Test cache miss"""
        cache = QueryCache()
        query = "SELECT * FROM users WHERE id = ?"
        params = ("nonexistent",)
        
        result = cache.get(query, params)
        assert result is None
        assert cache.get_stats()["misses"] == 1
    
    def test_cache_expiration(self):
        """Test cache expiration"""
        cache = QueryCache(default_ttl=1)
        query = "SELECT * FROM users"
        result = {"data": "test"}
        
        cache.set(query, result, ttl=1)
        assert cache.get(query) == result
        
        # Wait for expiration
        time.sleep(1.1)
        assert cache.get(query) is None
    
    def test_cache_invalidation(self):
        """Test cache invalidation"""
        cache = QueryCache()
        query = "SELECT * FROM users"
        result = {"data": "test"}
        
        cache.set(query, result)
        assert cache.get(query) == result
        
        cache.invalidate(query)
        assert cache.get(query) is None
    
    def test_cache_get_or_fetch(self):
        """Test get_or_fetch functionality"""
        cache = QueryCache()
        query = "SELECT * FROM users"
        
        call_count = 0
        def fetch_func():
            nonlocal call_count
            call_count += 1
            return {"data": "test"}
        
        # First call should fetch
        result1 = cache.get_or_fetch(query, fetch_func)
        assert result1 == {"data": "test"}
        assert call_count == 1
        
        # Second call should use cache
        result2 = cache.get_or_fetch(query, fetch_func)
        assert result2 == {"data": "test"}
        assert call_count == 1  # Should not have called fetch again
    
    def test_analytics_cache(self):
        """Test analytics cache"""
        cache = get_analytics_cache()
        start_date = "2024-01-01"
        end_date = "2024-01-31"
        trends = [{"date": "2024-01-01", "total_analyses": 10}]
        
        cache.set_trends(start_date, end_date, trends)
        cached = cache.get_trends(start_date, end_date)
        assert cached == trends


class TestDatabaseIndexes:
    """Test database indexes"""
    
    def test_indexes_created(self):
        """Test that indexes are created"""
        init_db()
        stats = get_database_statistics()
        assert len(stats["indexes"]) > 0
        assert any("user_id" in idx for idx in stats["indexes"])
        assert any("timestamp" in idx for idx in stats["indexes"])
    
    def test_index_effectiveness(self):
        """Test index effectiveness verification"""
        init_db()
        results = verify_index_effectiveness()
        assert "indexes_verified" in results
        assert "query_plans" in results
    
    def test_database_statistics(self):
        """Test database statistics"""
        init_db()
        stats = get_database_statistics()
        assert "tables" in stats
        assert "indexes" in stats
        assert "total_size_bytes" in stats
        assert "users" in stats["tables"]
        assert "analyses" in stats["tables"]


class TestPagination:
    """Test pagination functionality"""
    
    def test_get_all_users_pagination(self):
        """Test user listing pagination"""
        init_db()
        
        # Create test users
        for i in range(5):
            create_user(f"user{i}@example.com", "password123")
        
        # Get first page
        from database import get_all_users
        users_page1, total = get_all_users(page=1, per_page=2)
        assert len(users_page1) == 2
        assert total >= 5
        
        # Get second page
        users_page2, total = get_all_users(page=2, per_page=2)
        assert len(users_page2) == 2
        
        # Get third page (partial)
        users_page3, total = get_all_users(page=3, per_page=2)
        assert len(users_page3) >= 1
    
    def test_get_audit_logs_pagination(self):
        """Test audit logs pagination"""
        init_db()
        
        # Create test data
        from database import log_audit_action
        for i in range(5):
            log_audit_action(
                admin_id="admin-1",
                action="test_action",
                resource_type="test",
                resource_id=f"resource-{i}"
            )
        
        # Get paginated logs
        from database import get_audit_logs
        logs, total = get_audit_logs(page=1, per_page=2)
        assert len(logs) == 2
        assert total >= 5


class TestIntegration:
    """Integration tests for all optimization features"""
    
    def test_connection_pool_with_database_operations(self):
        """Test connection pool with actual database operations"""
        init_db()
        
        # Create user using pooled connection with unique email
        import os
        email = f"test-{os.urandom(4).hex()}@example.com"
        created = create_user(email, "password123")
        assert created is True
        
        # Verify user using pooled connection
        result = verify_user(email, "password123")
        assert result is not None
        assert result[0] is not None
    
    def test_caching_with_analytics(self):
        """Test caching with analytics queries"""
        init_db()
        
        # Create test data
        create_user("test@example.com", "password123")
        user_id, _ = verify_user("test@example.com", "password123")
        
        for i in range(3):
            store_analysis(
                text=f"Test message {i}",
                score=50 + i * 10,
                level="Suspicious" if i % 2 == 0 else "Safe",
                reasons=["Test reason"],
                user_id=user_id
            )
        
        # Get trends (should be cached)
        from datetime import datetime, timedelta
        today = datetime.utcnow().date()
        tomorrow = today + timedelta(days=1)
        
        trends1 = get_fraud_trends(str(today), str(tomorrow))
        assert len(trends1) > 0
        
        # Get trends again (should use cache)
        cache = get_analytics_cache()
        cached_trends = cache.get_trends(str(today), str(tomorrow))
        assert cached_trends == trends1
    
    def test_full_optimization_stack(self):
        """Test all optimization features working together"""
        init_db()
        
        # Create users with unique emails
        import os
        for i in range(3):
            email = f"user{i}-{os.urandom(4).hex()}@example.com"
            create_user(email, "password123")
        
        # Get system stats (uses connection pool)
        stats = get_system_stats()
        assert stats["total_users"] >= 3
        
        # Get database statistics (shows indexes)
        db_stats = get_database_statistics()
        assert len(db_stats["indexes"]) > 0
        
        # Verify pagination works
        from database import get_all_users
        users, total = get_all_users(page=1, per_page=2)
        assert len(users) == 2
        assert total >= 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
