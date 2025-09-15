import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Spotify API Configuration
    SPOTIPY_CLIENT_ID = os.getenv('SPOTIPY_CLIENT_ID')
    SPOTIPY_CLIENT_SECRET = os.getenv('SPOTIPY_CLIENT_SECRET')
    SPOTIPY_REDIRECT_URI = os.getenv('SPOTIPY_REDIRECT_URI', 'http://localhost:8888/callback')
    
    # Redis Configuration
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Cache Configuration
    CACHE_DEFAULT_TIMEOUT = 300  # 5 minutes
    CACHE_TYPE = 'redis'
    
    # Batch Processing Configuration
    MAX_BATCH_SIZE = 100
    RATE_LIMIT_DELAY = 0.1  # seconds between requests
