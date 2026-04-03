"""
Configuration settings for the recommendation engine
"""

import os
from pathlib import Path


class Settings:
    """Application settings and constants"""
    
    # Application info
    APP_NAME = "Recommendation Engine API"
    APP_VERSION = "1.0.0"
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    
    # Paths
    BASE_DIR = Path(__file__).parent.parent.parent
    DATA_DIR = BASE_DIR / "data"
    MODEL_DIR = BASE_DIR / "models_saved"
    
    # Dataset paths
    MOVIES_DATA = DATA_DIR / "movies.csv"
    RATINGS_DATA = DATA_DIR / "ratings.csv"
    USERS_DATA = DATA_DIR / "users.csv"
    
    # Model paths
    CONTENT_MODEL_PATH = MODEL_DIR / "content_model.pkl"
    CF_MODEL_PATH = MODEL_DIR / "cf_model.pkl"
    
    # ML Parameters
    N_RECOMMENDATIONS = 10
    MIN_RATING = 1.0
    MAX_RATING = 5.0
    TEST_SIZE = 0.2
    RANDOM_STATE = 42
    
    # Caching
    ENABLE_CACHE = True
    CACHE_TTL = 3600  # seconds
    
    # API
    API_PREFIX = "/api/v1"
    
    
settings = Settings()

# Create necessary directories
settings.MODEL_DIR.mkdir(parents=True, exist_ok=True)
