"""
Cache utility for storing recommendations
"""

from functools import lru_cache
from typing import Dict, List, Tuple
import time


class CacheManager:
    """Simple in-memory cache manager"""
    
    def __init__(self, ttl: int = 3600):
        """
        Initialize cache manager
        
        Args:
            ttl: Time to live in seconds
        """
        self.ttl = ttl
        self.cache: Dict[str, Tuple[any, float]] = {}
    
    def set(self, key: str, value: any) -> None:
        """Store value in cache"""
        self.cache[key] = (value, time.time())
    
    def get(self, key: str) -> any:
        """Retrieve value from cache if not expired"""
        if key not in self.cache:
            return None
        
        value, timestamp = self.cache[key]
        
        # Check if expired
        if time.time() - timestamp > self.ttl:
            del self.cache[key]
            return None
        
        return value
    
    def clear(self) -> None:
        """Clear all cache"""
        self.cache.clear()
    
    def exists(self, key: str) -> bool:
        """Check if key exists and is not expired"""
        return self.get(key) is not None


# Global cache instance
_cache = CacheManager()


def cache_get(key: str) -> any:
    """Get from global cache"""
    return _cache.get(key)


def cache_set(key: str, value: any) -> None:
    """Set in global cache"""
    _cache.set(key, value)


def cache_clear() -> None:
    """Clear global cache"""
    _cache.clear()
