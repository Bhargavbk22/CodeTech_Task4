"""
Recommendation service - main business logic layer
"""

import logging
from typing import List, Tuple, Dict, Optional
from pathlib import Path
import pandas as pd
from app.models import ContentBasedModel, CollaborativeFilteringModel
from app.utils import load_dataset, create_user_item_matrix, cache_get, cache_set
from app.config import settings

logger = logging.getLogger(__name__)


class RecommendationService:
    """Service for recommendations"""
    
    def __init__(self):
        self.content_model: Optional[ContentBasedModel] = None
        self.cf_model: Optional[CollaborativeFilteringModel] = None
        self.movies_df: Optional[pd.DataFrame] = None
        self.ratings_df: Optional[pd.DataFrame] = None
        self.user_item_matrix: Optional[pd.DataFrame] = None
        self.is_trained = False
    
    def load_models(self) -> bool:
        """Load pre-trained models from disk"""
        try:
            content_path = settings.CONTENT_MODEL_PATH
            cf_path = settings.CF_MODEL_PATH
            
            if content_path.exists():
                self.content_model = ContentBasedModel.load(content_path)
            
            if cf_path.exists():
                self.cf_model = CollaborativeFilteringModel.load(cf_path)
            
            self.is_trained = self.content_model is not None and self.cf_model is not None
            logger.info(f"Models loaded. Content: {self.content_model is not None}, CF: {self.cf_model is not None}")
            return self.is_trained
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            return False
    
    def train_models(self) -> bool:
        """Train recommendation models"""
        try:
            logger.info("Starting model training...")
            
            # Load data
            self.movies_df, self.ratings_df, _ = load_dataset(
                str(settings.MOVIES_DATA),
                str(settings.RATINGS_DATA)
            )
            
            # Train content-based model
            self.content_model = ContentBasedModel()
            content_trained = self.content_model.train(self.movies_df)
            
            # Train collaborative filtering model
            self.user_item_matrix = create_user_item_matrix(self.ratings_df)
            self.cf_model = CollaborativeFilteringModel()
            cf_trained = self.cf_model.train(self.user_item_matrix)
            
            if content_trained and cf_trained:
                # Save models
                settings.MODEL_DIR.mkdir(parents=True, exist_ok=True)
                self.content_model.save(settings.CONTENT_MODEL_PATH)
                self.cf_model.save(settings.CF_MODEL_PATH)
                
                self.is_trained = True
                logger.info("Model training completed and models saved")
                return True
            else:
                logger.error("Failed to train one or more models")
                return False
        except Exception as e:
            logger.error(f"Error during model training: {e}")
            return False
    
    def get_user_recommendations(self, user_id: int, method: str = 'hybrid', n_recommendations: int = 10) -> List[Dict]:
        """
        Get recommendations for a user
        
        Args:
            user_id: User ID
            method: 'content', 'collaborative', or 'hybrid'
            n_recommendations: Number of recommendations
        
        Returns:
            List of recommendation dictionaries
        """
        try:
            # Check cache
            cache_key = f"user_{user_id}_{method}_{n_recommendations}"
            cached = cache_get(cache_key)
            if cached and settings.ENABLE_CACHE:
                logger.info(f"Returning cached recommendations for user {user_id}")
                return cached
            
            if not self.is_trained:
                logger.warning("Models not trained yet")
                return []
            
            if method == 'collaborative' and self.cf_model:
                recommendations = self._get_cf_recommendations(user_id, n_recommendations)
            elif method == 'content' and self.content_model:
                recommendations = self._get_content_recommendations(user_id, n_recommendations)
            else:
                # Hybrid approach
                recommendations = self._get_hybrid_recommendations(user_id, n_recommendations)
            
            # Format recommendations
            formatted_recs = self._format_recommendations(recommendations)
            
            # Cache results
            if settings.ENABLE_CACHE:
                cache_set(cache_key, formatted_recs)
            
            return formatted_recs
        except Exception as e:
            logger.error(f"Error getting user recommendations: {e}")
            return []
    
    def get_similar_items(self, item_id: int, n_similar: int = 10) -> List[Dict]:
        """
        Get items similar to a given item
        
        Args:
            item_id: Item (movie) ID
            n_similar: Number of similar items to return
        
        Returns:
            List of similar items
        """
        try:
            # Check cache
            cache_key = f"similar_{item_id}_{n_similar}"
            cached = cache_get(cache_key)
            if cached and settings.ENABLE_CACHE:
                logger.info(f"Returning cached similar items for item {item_id}")
                return cached
            
            if not self.content_model:
                logger.warning("Content model not trained")
                return []
            
            similar = self.content_model.get_recommendations(item_id, n_similar)
            formatted = self._format_recommendations(similar)
            
            # Cache results
            if settings.ENABLE_CACHE:
                cache_set(cache_key, formatted)
            
            return formatted
        except Exception as e:
            logger.error(f"Error getting similar items: {e}")
            return []
    
    def _get_cf_recommendations(self, user_id: int, n: int) -> List[Tuple[int, float]]:
        """Get collaborative filtering recommendations"""
        return self.cf_model.get_recommendations(user_id, n)
    
    def _get_content_recommendations(self, user_id: int, n: int) -> List[Tuple[int, float]]:
        """Get content-based recommendations"""
        try:
            # Get user's rated items
            if user_id not in self.user_item_matrix.index:
                return []
            
            user_ratings = self.user_item_matrix.loc[user_id]
            rated_items = user_ratings[user_ratings > 0].index.tolist()
            
            if not rated_items:
                return []
            
            # Get recommendations for each rated item
            all_recommendations = {}
            for item_id in rated_items:
                similar = self.content_model.get_recommendations(item_id, n * 2)
                for rec_id, score in similar:
                    if rec_id not in rated_items:
                        if rec_id not in all_recommendations:
                            all_recommendations[rec_id] = 0
                        all_recommendations[rec_id] += score
            
            # Sort and return top N
            sorted_recs = sorted(all_recommendations.items(), key=lambda x: x[1], reverse=True)[:n]
            return sorted_recs
        except Exception as e:
            logger.error(f"Error in content-based recommendations: {e}")
            return []
    
    def _get_hybrid_recommendations(self, user_id: int, n: int) -> List[Tuple[int, float]]:
        """Get hybrid recommendations combining both approaches"""
        try:
            cf_recs = self._get_cf_recommendations(user_id, n * 2)
            content_recs = self._get_content_recommendations(user_id, n * 2)
            
            # Combine recommendations
            combined = {}
            
            for item_id, score in cf_recs:
                combined[item_id] = combined.get(item_id, 0) + score * 0.6
            
            for item_id, score in content_recs:
                combined[item_id] = combined.get(item_id, 0) + score * 0.4
            
            # Sort and return top N
            sorted_recs = sorted(combined.items(), key=lambda x: x[1], reverse=True)[:n]
            return sorted_recs
        except Exception as e:
            logger.error(f"Error in hybrid recommendations: {e}")
            return []
    
    def _format_recommendations(self, recommendations: List[Tuple[int, float]]) -> List[Dict]:
        """Format recommendations with movie details"""
        try:
            formatted = []
            for movie_id, score in recommendations:
                movie_info = self._get_movie_info(movie_id)
                if movie_info:
                    movie_info['score'] = round(score, 3)
                    formatted.append(movie_info)
            return formatted
        except Exception as e:
            logger.error(f"Error formatting recommendations: {e}")
            return []
    
    def _get_movie_info(self, movie_id: int) -> Optional[Dict]:
        """Get movie information"""
        try:
            if self.movies_df is None:
                return None
            
            movie = self.movies_df[self.movies_df['movieId'] == movie_id]
            if movie.empty:
                return None
            
            return {
                'movieId': int(movie['movieId'].iloc[0]),
                'title': movie['title'].iloc[0],
                'genres': movie['genres'].iloc[0]
            }
        except Exception as e:
            logger.error(f"Error getting movie info: {e}")
            return None
    
    def clear_cache(self):
        """Clear recommendation cache"""
        from app.utils import cache_clear
        cache_clear()
        logger.info("Cache cleared")


# Global service instance
_service = None


def get_recommendation_service() -> RecommendationService:
    """Get or create recommendation service instance"""
    global _service
    if _service is None:
        _service = RecommendationService()
    return _service
