"""Disk-based caching for multimodal processing results."""

import diskcache as dc
from pathlib import Path
import hashlib


class MultimodalCache:
    """Disk-based cache for multimodal processing results."""
    
    def __init__(self, cache_dir: str = '.cache/multimodal'):
        """Initialize cache with specified directory."""
        Path(cache_dir).mkdir(parents=True, exist_ok=True)
        self.cache = dc.Cache(cache_dir)
    
    def get_cache_key(self, slide_image_bytes: bytes, transcript: str, model: str) -> str:
        """
        Generate unique cache key for slide processing.
        
        Args:
            slide_image_bytes: Rendered slide image
            transcript: Transcript text for this slide
            model: Model name
            
        Returns:
            SHA256 hash as cache key
        """
        content = slide_image_bytes + transcript.encode() + model.encode()
        return hashlib.sha256(content).hexdigest()
    
    def get(self, key: str):
        """Retrieve cached value."""
        return self.cache.get(key)
    
    def set(self, key: str, value, expire: int = 86400 * 30):
        """
        Store value with expiration (default 30 days).
        
        Args:
            key: Cache key
            value: Value to cache
            expire: Expiration time in seconds
        """
        self.cache.set(key, value, expire=expire)
    
    def delete(self, key: str):
        """Delete specific cache entry."""
        return self.cache.delete(key)
    
    def clear(self):
        """Clear all cache."""
        self.cache.clear()
    
    def stats(self):
        """
        Get cache statistics.
        
        Returns:
            Dictionary with size and volume information
        """
        return {
            'size': len(self.cache),
            'volume_mb': self.cache.volume() / (1024 * 1024)
        }
