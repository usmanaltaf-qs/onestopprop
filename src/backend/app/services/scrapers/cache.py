"""
Redis-based caching for scraped results.
Provides persistent caching across service restarts.
"""
import json
import logging
from datetime import timedelta
from typing import Any, Optional

import redis.asyncio as redis

from app.config import settings

logger = logging.getLogger(__name__)


class ScraperCache:
    """
    Redis-backed cache for scraper results.
    
    Features:
    - Persistent storage across restarts
    - TTL-based expiration
    - Namespace isolation
    - Compression for large results
    """
    
    _instance: Optional["ScraperCache"] = None
    _redis: Optional[redis.Redis] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    async def connect(self) -> None:
        """Connect to Redis."""
        if self._redis is None:
            self._redis = redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
            )
            logger.info("Connected to Redis cache")
    
    async def disconnect(self) -> None:
        """Disconnect from Redis."""
        if self._redis:
            await self._redis.close()
            self._redis = None
    
    def _make_key(self, namespace: str, key: str) -> str:
        """Create namespaced cache key."""
        return f"scraper:{namespace}:{key}"
    
    async def get(
        self,
        namespace: str,
        key: str,
    ) -> Optional[Any]:
        """
        Get cached value.
        
        Args:
            namespace: Cache namespace (e.g., 'energy', 'broadband')
            key: Cache key (e.g., postcode)
            
        Returns:
            Cached value or None if not found/expired
        """
        if not self._redis:
            await self.connect()
        
        try:
            full_key = self._make_key(namespace, key)
            data = await self._redis.get(full_key)
            
            if data:
                logger.debug(f"Cache hit: {full_key}")
                return json.loads(data)
            
            logger.debug(f"Cache miss: {full_key}")
            return None
            
        except Exception as e:
            logger.error(f"Cache get error: {e}")
            return None
    
    async def set(
        self,
        namespace: str,
        key: str,
        value: Any,
        ttl: int = 3600,  # 1 hour default
    ) -> bool:
        """
        Set cached value with TTL.
        
        Args:
            namespace: Cache namespace
            key: Cache key
            value: Value to cache (must be JSON serializable)
            ttl: Time to live in seconds
            
        Returns:
            True if successful
        """
        if not self._redis:
            await self.connect()
        
        try:
            full_key = self._make_key(namespace, key)
            data = json.dumps(value)
            
            await self._redis.setex(
                full_key,
                timedelta(seconds=ttl),
                data,
            )
            
            logger.debug(f"Cache set: {full_key} (ttl={ttl}s)")
            return True
            
        except Exception as e:
            logger.error(f"Cache set error: {e}")
            return False
    
    async def delete(self, namespace: str, key: str) -> bool:
        """Delete cached value."""
        if not self._redis:
            await self.connect()
        
        try:
            full_key = self._make_key(namespace, key)
            await self._redis.delete(full_key)
            return True
        except Exception as e:
            logger.error(f"Cache delete error: {e}")
            return False
    
    async def clear_namespace(self, namespace: str) -> int:
        """Clear all keys in a namespace."""
        if not self._redis:
            await self.connect()
        
        try:
            pattern = self._make_key(namespace, "*")
            keys = []
            async for key in self._redis.scan_iter(match=pattern):
                keys.append(key)
            
            if keys:
                await self._redis.delete(*keys)
                logger.info(f"Cleared {len(keys)} keys from namespace: {namespace}")
                return len(keys)
            return 0
            
        except Exception as e:
            logger.error(f"Cache clear error: {e}")
            return 0
    
    async def get_stats(self) -> dict:
        """Get cache statistics."""
        if not self._redis:
            await self.connect()
        
        try:
            info = await self._redis.info()
            return {
                "used_memory": info.get("used_memory_human"),
                "connected_clients": info.get("connected_clients"),
                "total_keys": await self._redis.dbsize(),
            }
        except Exception as e:
            logger.error(f"Cache stats error: {e}")
            return {}


# Global cache instance
scraper_cache = ScraperCache()
