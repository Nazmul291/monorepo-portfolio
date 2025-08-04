import os
from dataclasses import dataclass
from typing import Optional

@dataclass
class AnalyticsConfig:
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    allowed_file_types: tuple = ('.csv', '.json', '.xlsx', '.parquet')
    cache_ttl: int = 3600  # 1 hour
    max_cache_size: int = 1000
    enable_profiling: bool = False
    
@dataclass
class DatabaseConfig:
    url: Optional[str] = os.environ.get('DATABASE_URL')
    pool_size: int = 10
    pool_timeout: int = 30
    
@dataclass
class AppConfig:
    debug: bool = os.environ.get('FLASK_ENV') == 'development'
    secret_key: str = os.environ.get('SECRET_KEY', 'dev-secret-key')
    upload_folder: str = os.path.join(os.path.dirname(__file__), '../../uploads')
    temp_folder: str = os.path.join(os.path.dirname(__file__), '../../temp')
    
class Config:
    analytics = AnalyticsConfig()
    database = DatabaseConfig()
    app = AppConfig()
    
config = Config()