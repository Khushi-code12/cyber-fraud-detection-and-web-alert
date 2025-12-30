"""
Database connection pooling for SQLite
Provides efficient connection management with configurable pool sizes
"""
import sqlite3
import threading
from queue import Queue, Empty
from typing import Optional
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "fraud.db")


class ConnectionPool:
    """
    Thread-safe connection pool for SQLite database
    Manages a pool of database connections to improve performance
    """
    
    def __init__(self, database_path: str = DB_PATH, min_size: int = 5, max_size: int = 20, timeout: int = 30):
        """
        Initialize connection pool
        
        Args:
            database_path: Path to SQLite database file
            min_size: Minimum number of connections to maintain
            max_size: Maximum number of connections allowed
            timeout: Timeout in seconds for acquiring a connection
        """
        self.database_path = database_path
        self.min_size = min_size
        self.max_size = max_size
        self.timeout = timeout
        self.pool = Queue(maxsize=max_size)
        self.lock = threading.Lock()
        self.active_connections = 0
        self.stats = {
            "total_acquired": 0,
            "total_released": 0,
            "peak_active": 0,
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Initialize minimum connections
        self._initialize_pool()
    
    def _initialize_pool(self):
        """Initialize the pool with minimum number of connections"""
        for _ in range(self.min_size):
            try:
                conn = self._create_connection()
                self.pool.put(conn, block=False)
            except Exception as e:
                print(f"Error initializing connection pool: {str(e)}")
    
    def _create_connection(self) -> sqlite3.Connection:
        """
        Create a new database connection
        
        Returns:
            SQLite connection object
        """
        conn = sqlite3.connect(self.database_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        # Enable foreign keys
        conn.execute("PRAGMA foreign_keys = ON")
        return conn
    
    def acquire(self, timeout: Optional[int] = None) -> sqlite3.Connection:
        """
        Acquire a connection from the pool
        
        Args:
            timeout: Optional timeout in seconds (uses pool timeout if not specified)
        
        Returns:
            SQLite connection object
        
        Raises:
            TimeoutError: If no connection available within timeout
        """
        if timeout is None:
            timeout = self.timeout
        
        try:
            # Try to get existing connection from pool
            conn = self.pool.get(timeout=timeout)
        except Empty:
            # If pool is empty and we haven't reached max, create new connection
            with self.lock:
                if self.active_connections < self.max_size:
                    self.active_connections += 1
                    conn = self._create_connection()
                else:
                    raise TimeoutError(f"Could not acquire connection within {timeout} seconds")
        
        with self.lock:
            self.active_connections += 1
            self.stats["total_acquired"] += 1
            if self.active_connections > self.stats["peak_active"]:
                self.stats["peak_active"] = self.active_connections
        
        return conn
    
    def release(self, conn: sqlite3.Connection):
        """
        Release a connection back to the pool
        
        Args:
            conn: SQLite connection object to release
        """
        if conn is None:
            return
        
        try:
            # Rollback any pending transactions
            conn.rollback()
            
            # Return to pool if not full
            try:
                self.pool.put(conn, block=False)
            except:
                # Pool is full, close the connection
                conn.close()
        except Exception as e:
            print(f"Error releasing connection: {str(e)}")
            try:
                conn.close()
            except:
                pass
        finally:
            with self.lock:
                self.active_connections = max(0, self.active_connections - 1)
                self.stats["total_released"] += 1
    
    def close_all(self):
        """Close all connections in the pool"""
        while not self.pool.empty():
            try:
                conn = self.pool.get_nowait()
                conn.close()
            except:
                pass
        
        with self.lock:
            self.active_connections = 0
    
    def get_stats(self) -> dict:
        """
        Get pool statistics
        
        Returns:
            Dictionary with pool statistics
        """
        with self.lock:
            return {
                **self.stats,
                "current_active": self.active_connections,
                "pool_size": self.pool.qsize(),
                "min_size": self.min_size,
                "max_size": self.max_size
            }
    
    def health_check(self) -> bool:
        """
        Check if pool is healthy by testing a connection
        
        Returns:
            True if pool is healthy, False otherwise
        """
        try:
            conn = self.acquire(timeout=5)
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            self.release(conn)
            return True
        except Exception as e:
            print(f"Pool health check failed: {str(e)}")
            return False


# Global connection pool instance
_pool: Optional[ConnectionPool] = None


def get_pool(min_size: int = 5, max_size: int = 20) -> ConnectionPool:
    """
    Get or create the global connection pool
    
    Args:
        min_size: Minimum pool size
        max_size: Maximum pool size
    
    Returns:
        ConnectionPool instance
    """
    global _pool
    if _pool is None:
        _pool = ConnectionPool(min_size=min_size, max_size=max_size)
    return _pool


def get_connection(timeout: Optional[int] = None) -> sqlite3.Connection:
    """
    Get a connection from the pool
    
    Args:
        timeout: Optional timeout in seconds
    
    Returns:
        SQLite connection object
    """
    pool = get_pool()
    return pool.acquire(timeout=timeout)


def release_connection(conn: sqlite3.Connection):
    """
    Release a connection back to the pool
    
    Args:
        conn: SQLite connection object
    """
    pool = get_pool()
    pool.release(conn)


def close_pool():
    """Close all connections in the pool"""
    global _pool
    if _pool:
        _pool.close_all()
        _pool = None


class PooledConnection:
    """
    Context manager for acquiring and releasing connections from the pool
    
    Usage:
        with PooledConnection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users")
    """
    
    def __init__(self, timeout: Optional[int] = None):
        """
        Initialize pooled connection context manager
        
        Args:
            timeout: Optional timeout in seconds
        """
        self.timeout = timeout
        self.conn = None
    
    def __enter__(self) -> sqlite3.Connection:
        """Acquire connection from pool"""
        self.conn = get_connection(timeout=self.timeout)
        return self.conn
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Release connection back to pool"""
        if self.conn:
            release_connection(self.conn)
        return False
