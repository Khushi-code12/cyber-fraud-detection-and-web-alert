"""
Query caching layer for frequently accessed data
Improves performance by caching database query results
"""
import hashlib
import json
import threading
from datetime import datetime, timedelta
from typing import Any, Optional, Callable, Dict
import time


class QueryCache:
    """
    Thread-safe query cache for database results
    Caches frequently accessed queries with configurable TTL
    """
    
    def __init__(self, default_ttl: int = 300):
        """
        Initialize query cache
        
        Args:
            default_ttl: Default time-to-live for cache entries in seconds (default: 5 minutes)
        """
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl
        self.lock = threading.Lock()
        self.stats = {
            "hits": 0,
            "misses": 0,
            "evictions": 0,
            "created_at": datetime.utcnow().isoformat()
        }
    
    def _generate_key(self, query: str, params: tuple = None) -> str:
        """
        Generate cache key from query and parameters
        
        Args:
            query: SQL query string
            params: Query parameters tuple
        
        Returns:
            Cache key string
        """
        key_data = f"{query}:{json.dumps(params) if params else ''}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, query: str, params: tuple = None) -> Optional[Any]:
        """
        Get cached query result
        
        Args:
            query: SQL query string
            params: Query parameters tuple
        
        Returns:
            Cached result or None if not found or expired
        """
        key = self._generate_key(query, params)
        
        with self.lock:
            if key in self.cache:
                entry = self.cache[key]
                
                # Check if expired
                if datetime.utcnow() < entry["expires_at"]:
                    self.stats["hits"] += 1
                    return entry["result"]
                else:
                    # Remove expired entry
                    del self.cache[key]
                    self.stats["evictions"] += 1
            
            self.stats["misses"] += 1
            return None
    
    def set(self, query: str, result: Any, params: tuple = None, ttl: Optional[int] = None):
        """
        Cache query result
        
        Args:
            query: SQL query string
            result: Query result to cache
            params: Query parameters tuple
            ttl: Time-to-live in seconds (uses default if not specified)
        """
        if ttl is None:
            ttl = self.default_ttl
        
        key = self._generate_key(query, params)
        
        with self.lock:
            self.cache[key] = {
                "result": result,
                "expires_at": datetime.utcnow() + timedelta(seconds=ttl),
                "created_at": datetime.utcnow().isoformat(),
                "ttl": ttl
            }
    
    def get_or_fetch(self, query: str, fetch_func: Callable, params: tuple = None, ttl: Optional[int] = None) -> Any:
        """
        Get cached result or fetch from database if not cached
        
        Args:
            query: SQL query string
            fetch_func: Function to call if cache miss (should return result)
            params: Query parameters tuple
            ttl: Time-to-live in seconds
        
        Returns:
            Cached or freshly fetched result
        """
        # Try to get from cache
        result = self.get(query, params)
        if result is not None:
            return result
        
        # Cache miss - fetch from database
        result = fetch_func()
        
        # Cache the result
        self.set(query, result, params, ttl)
        
        return result
    
    def invalidate(self, query: str = None, params: tuple = None):
        """
        Invalidate cache entries
        
        Args:
            query: Specific query to invalidate (invalidates all if not specified)
            params: Query parameters to match
        """
        with self.lock:
            if query is None:
                # Clear entire cache
                self.cache.clear()
            else:
                # Invalidate specific query
                key = self._generate_key(query, params)
                if key in self.cache:
                    del self.cache[key]
    
    def invalidate_pattern(self, pattern: str):
        """
        Invalidate cache entries matching a pattern
        
        Args:
            pattern: Pattern to match in query (e.g., "SELECT * FROM users")
        """
        with self.lock:
            keys_to_delete = []
            for key, entry in self.cache.items():
                # This is a simple pattern match - could be enhanced
                if pattern.lower() in entry.get("query", "").lower():
                    keys_to_delete.append(key)
            
            for key in keys_to_delete:
                del self.cache[key]
    
    def clear(self):
        """Clear all cache entries"""
        with self.lock:
            self.cache.clear()
    
    def get_stats(self) -> Dict:
        """
        Get cache statistics
        
        Returns:
            Dictionary with cache statistics
        """
        with self.lock:
            total_requests = self.stats["hits"] + self.stats["misses"]
            hit_rate = (self.stats["hits"] / total_requests * 100) if total_requests > 0 else 0
            
            return {
                **self.stats,
                "total_requests": total_requests,
                "hit_rate": round(hit_rate, 2),
                "cache_size": len(self.cache),
                "memory_usage_estimate": sum(
                    len(json.dumps(entry["result"]))
                    for entry in self.cache.values()
                )
            }
    
    def cleanup_expired(self):
        """Remove all expired entries from cache"""
        now = datetime.utcnow()
        with self.lock:
            expired_keys = [
                key for key, entry in self.cache.items()
                if now >= entry["expires_at"]
            ]
            
            for key in expired_keys:
                del self.cache[key]
                self.stats["evictions"] += 1


# Global cache instance
_cache: Optional[QueryCache] = None


def get_cache(default_ttl: int = 300) -> QueryCache:
    """
    Get or create the global query cache
    
    Args:
        default_ttl: Default time-to-live for cache entries
    
    Returns:
        QueryCache instance
    """
    global _cache
    if _cache is None:
        _cache = QueryCache(default_ttl=default_ttl)
    return _cache


def cache_query(query: str, fetch_func: Callable, params: tuple = None, ttl: Optional[int] = None) -> Any:
    """
    Execute query with caching
    
    Args:
        query: SQL query string
        fetch_func: Function to call if cache miss
        params: Query parameters
        ttl: Time-to-live in seconds
    
    Returns:
        Cached or freshly fetched result
    """
    cache = get_cache()
    return cache.get_or_fetch(query, fetch_func, params, ttl)


def invalidate_cache(query: str = None, params: tuple = None):
    """
    Invalidate cache entries
    
    Args:
        query: Specific query to invalidate
        params: Query parameters
    """
    cache = get_cache()
    cache.invalidate(query, params)


def clear_cache():
    """Clear all cache entries"""
    cache = get_cache()
    cache.clear()


class CachedQuery:
    """
    Decorator for caching query results
    
    Usage:
        @CachedQuery(ttl=300)
        def get_user_by_id(user_id):
            # Database query here
            return user_data
    """
    
    def __init__(self, ttl: Optional[int] = None):
        """
        Initialize cached query decorator
        
        Args:
            ttl: Time-to-live in seconds
        """
        self.ttl = ttl
    
    def __call__(self, func: Callable) -> Callable:
        """
        Decorate function to cache results
        
        Args:
            func: Function to decorate
        
        Returns:
            Decorated function
        """
        def wrapper(*args, **kwargs):
            cache = get_cache()
            
            # Generate cache key from function name and arguments
            key_data = f"{func.__name__}:{json.dumps([args, kwargs], default=str)}"
            key = hashlib.md5(key_data.encode()).hexdigest()
            
            # Try to get from cache
            result = cache.get(key)
            if result is not None:
                return result
            
            # Cache miss - execute function
            result = func(*args, **kwargs)
            
            # Cache the result
            cache.set(key, result, ttl=self.ttl)
            
            return result
        
        return wrapper


# Specific cache instances for different data types

class FraudDatabaseCache:
    """Cache for fraud database lookups"""
    
    def __init__(self):
        self.cache = QueryCache(default_ttl=3600)  # 1 hour TTL
    
    def get_fraud_patterns(self) -> Optional[Dict]:
        """Get cached fraud patterns"""
        return self.cache.get("fraud_patterns")
    
    def set_fraud_patterns(self, patterns: Dict):
        """Cache fraud patterns"""
        self.cache.set("fraud_patterns", patterns, ttl=3600)
    
    def invalidate_fraud_patterns(self):
        """Invalidate fraud patterns cache"""
        self.cache.invalidate("fraud_patterns")


class AnalyticsCache:
    """Cache for analytics data"""
    
    def __init__(self):
        self.cache = QueryCache(default_ttl=600)  # 10 minutes TTL
    
    def get_trends(self, start_date: str, end_date: str) -> Optional[list]:
        """Get cached trends data"""
        key = f"trends:{start_date}:{end_date}"
        return self.cache.get(key)
    
    def set_trends(self, start_date: str, end_date: str, trends: list):
        """Cache trends data"""
        key = f"trends:{start_date}:{end_date}"
        self.cache.set(key, trends, ttl=600)
    
    def invalidate_trends(self):
        """Invalidate all trends cache"""
        self.cache.invalidate_pattern("trends:")
    
    def get_threat_analysis(self, start_date: str, end_date: str) -> Optional[Dict]:
        """Get cached threat analysis"""
        key = f"threats:{start_date}:{end_date}"
        return self.cache.get(key)
    
    def set_threat_analysis(self, start_date: str, end_date: str, threats: Dict):
        """Cache threat analysis"""
        key = f"threats:{start_date}:{end_date}"
        self.cache.set(key, threats, ttl=600)
    
    def invalidate_threat_analysis(self):
        """Invalidate all threat analysis cache"""
        self.cache.invalidate_pattern("threats:")


# Global cache instances
_fraud_cache = FraudDatabaseCache()
_analytics_cache = AnalyticsCache()


def get_fraud_cache() -> FraudDatabaseCache:
    """Get fraud database cache instance"""
    return _fraud_cache


def get_analytics_cache() -> AnalyticsCache:
    """Get analytics cache instance"""
    return _analytics_cache
