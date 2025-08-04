from functools import wraps, lru_cache
from flask import request, jsonify
import hashlib
import json
import time
from typing import Any, Dict, Optional
from collections import OrderedDict
from threading import Lock
from src.config.config import config

class CacheManager:
    def __init__(self, max_size: int = None, ttl: int = None):
        self.max_size = max_size or config.analytics.max_cache_size
        self.ttl = ttl or config.analytics.cache_ttl
        self.cache: OrderedDict = OrderedDict()
        self.timestamps: Dict[str, float] = {}
        self.lock = Lock()
    
    def _generate_key(self, *args, **kwargs) -> str:
        key_data = {
            'args': args,
            'kwargs': kwargs
        }
        key_str = json.dumps(key_data, sort_keys=True, default=str)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        with self.lock:
            if key not in self.cache:
                return None
            
            if time.time() - self.timestamps[key] > self.ttl:
                del self.cache[key]
                del self.timestamps[key]
                return None
            
            self.cache.move_to_end(key)
            return self.cache[key]
    
    def set(self, key: str, value: Any) -> None:
        with self.lock:
            if key in self.cache:
                self.cache.move_to_end(key)
            else:
                if len(self.cache) >= self.max_size:
                    oldest_key = next(iter(self.cache))
                    del self.cache[oldest_key]
                    del self.timestamps[oldest_key]
            
            self.cache[key] = value
            self.timestamps[key] = time.time()
    
    def clear(self) -> None:
        with self.lock:
            self.cache.clear()
            self.timestamps.clear()
    
    def stats(self) -> Dict[str, Any]:
        with self.lock:
            return {
                'size': len(self.cache),
                'max_size': self.max_size,
                'ttl': self.ttl,
                'oldest_entry': min(self.timestamps.values()) if self.timestamps else None,
                'newest_entry': max(self.timestamps.values()) if self.timestamps else None
            }

cache_manager = CacheManager()

def cache_response(ttl: Optional[int] = None, key_prefix: str = ''):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            cache_key = key_prefix + cache_manager._generate_key(
                request.path,
                request.args.to_dict(),
                request.get_json(silent=True)
            )
            
            cached_result = cache_manager.get(cache_key)
            if cached_result is not None:
                response, status_code = cached_result
                return jsonify({**response, '_cached': True}), status_code
            
            result = f(*args, **kwargs)
            
            if isinstance(result, tuple):
                response, status_code = result
            else:
                response, status_code = result, 200
            
            if status_code == 200:
                cache_manager.set(cache_key, (response.json if hasattr(response, 'json') else response, status_code))
            
            return response, status_code
        return decorated_function
    return decorator

def invalidate_cache(pattern: Optional[str] = None):
    if pattern:
        with cache_manager.lock:
            keys_to_delete = [k for k in cache_manager.cache.keys() if pattern in k]
            for key in keys_to_delete:
                del cache_manager.cache[key]
                del cache_manager.timestamps[key]
    else:
        cache_manager.clear()

@lru_cache(maxsize=128)
def memoize_computation(func_name: str, *args) -> Any:
    return func_name, args