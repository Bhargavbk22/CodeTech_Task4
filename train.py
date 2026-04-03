"""
Script to train and save models
Can be run standalone or imported as a module
"""

import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services import get_recommendation_service
from app.utils import setup_logging

# Setup logging
setup_logging(logging.INFO)
logger = logging.getLogger(__name__)


def train_models():
    """Train recommendation models"""
    logger.info("Initializing recommendation service...")
    service = get_recommendation_service()
    
    logger.info("Training models...")
    success = service.train_models()
    
    if success:
        logger.info("✓ Models trained successfully!")
        logger.info(f"✓ Content-based model: {service.content_model is not None}")
        logger.info(f"✓ Collaborative filtering model: {service.cf_model is not None}")
        
        # Print some statistics
        if service.movies_df is not None:
            logger.info(f"✓ Loaded {len(service.movies_df)} movies")
        if service.ratings_df is not None:
            logger.info(f"✓ Loaded {len(service.ratings_df)} ratings")
        if service.user_item_matrix is not None:
            logger.info(f"✓ User-item matrix shape: {service.user_item_matrix.shape}")
        
        return True
    else:
        logger.error("✗ Failed to train models")
        return False


if __name__ == "__main__":
    success = train_models()
    sys.exit(0 if success else 1)
