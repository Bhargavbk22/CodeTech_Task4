"""
ML Models for recommendations
"""

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import NMF
import pickle
import logging
from typing import List, Tuple, Dict
from pathlib import Path

logger = logging.getLogger(__name__)


class ContentBasedModel:
    """Content-based recommendation model using TF-IDF and cosine similarity"""
    
    def __init__(self):
        self.tfidf_vectorizer = None
        self.movie_features = None
        self.similarity_matrix = None
        self.movies_df = None
    
    def train(self, movies_df: pd.DataFrame, feature_column: str = 'genres'):
        """
        Train content-based model
        
        Args:
            movies_df: DataFrame with movies data
            feature_column: Column to use for feature extraction
        """
        try:
            self.movies_df = movies_df.copy()
            
            # Handle missing values
            movies_df[feature_column] = movies_df[feature_column].fillna('')
            
            # Create TF-IDF vectors
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=100,
                stop_words='english',
                analyzer='char',
                ngram_range=(2, 3)
            )
            
            self.movie_features = self.tfidf_vectorizer.fit_transform(
                movies_df[feature_column].astype(str)
            )
            
            # Calculate similarity matrix
            self.similarity_matrix = cosine_similarity(self.movie_features)
            
            logger.info(f"Content-based model trained with {len(movies_df)} movies")
            return True
        except Exception as e:
            logger.error(f"Error training content-based model: {e}")
            return False
    
    def get_recommendations(self, movie_id: int, n_recommendations: int = 10) -> List[Tuple[int, float]]:
        """
        Get similar movies using content-based filtering
        
        Args:
            movie_id: ID of movie to find similar movies for
            n_recommendations: Number of recommendations to return
        
        Returns:
            List of (movie_id, similarity_score) tuples
        """
        try:
            if self.similarity_matrix is None:
                raise ValueError("Model not trained yet")
            
            # Find movies with matching ID
            matching_indices = self.movies_df.index[self.movies_df['movieId'] == movie_id].tolist()
            
            if not matching_indices:
                logger.warning(f"Movie ID {movie_id} not found")
                return []
            
            movie_idx = matching_indices[0]
            
            # Get similarity scores
            similarity_scores = self.similarity_matrix[movie_idx]
            
            # Sort and get top N (excluding the movie itself)
            similar_indices = np.argsort(similarity_scores)[::-1][1:n_recommendations+1]
            similar_scores = similarity_scores[similar_indices]
            
            # Convert indices back to movie IDs
            recommendations = []
            for idx, score in zip(similar_indices, similar_scores):
                movie_id_rec = self.movies_df.iloc[idx]['movieId']
                recommendations.append((int(movie_id_rec), float(score)))
            
            return recommendations
        except Exception as e:
            logger.error(f"Error getting content-based recommendations: {e}")
            return []
    
    def save(self, path: Path):
        """Save model to disk"""
        try:
            with open(path, 'wb') as f:
                pickle.dump(self, f)
            logger.info(f"Content-based model saved to {path}")
        except Exception as e:
            logger.error(f"Error saving model: {e}")
    
    @staticmethod
    def load(path: Path):
        """Load model from disk"""
        try:
            with open(path, 'rb') as f:
                model = pickle.load(f)
            logger.info(f"Content-based model loaded from {path}")
            return model
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return None


class CollaborativeFilteringModel:
    """Collaborative filtering model using NMF"""
    
    def __init__(self, n_factors: int = 15):
        self.n_factors = n_factors
        self.nmf_model = None
        self.user_item_matrix = None
        self.user_factors = None
        self.item_factors = None
        self.movie_ids = None
        self.user_ids = None
    
    def train(self, user_item_matrix: pd.DataFrame, n_iter: int = 200):
        """
        Train collaborative filtering model
        
        Args:
            user_item_matrix: User-Item interaction matrix
            n_iter: Number of iterations for NMF
        """
        try:
            self.user_item_matrix = user_item_matrix.copy()
            self.user_ids = user_item_matrix.index.tolist()
            self.movie_ids = user_item_matrix.columns.tolist()
            
            # Train NMF model
            self.nmf_model = NMF(
                n_components=self.n_factors,
                init='random',
                random_state=42,
                max_iter=n_iter,
                verbose=0
            )
            
            self.user_factors = self.nmf_model.fit_transform(user_item_matrix)
            self.item_factors = self.nmf_model.components_.T
            
            logger.info(f"Collaborative Filtering model trained with {len(user_item_matrix)} users and {len(user_item_matrix.columns)} items")
            return True
        except Exception as e:
            logger.error(f"Error training collaborative filtering model: {e}")
            return False
    
    def get_recommendations(self, user_id: int, n_recommendations: int = 10) -> List[Tuple[int, float]]:
        """
        Get recommendations for a user using collaborative filtering
        
        Args:
            user_id: ID of user
            n_recommendations: Number of recommendations
        
        Returns:
            List of (movie_id, predicted_rating) tuples
        """
        try:
            if self.user_factors is None:
                raise ValueError("Model not trained yet")
            
            if user_id not in self.user_ids:
                logger.warning(f"User ID {user_id} not found in training data")
                return []
            
            user_idx = self.user_ids.index(user_id)
            
            # Predict ratings for all items
            user_profile = self.user_factors[user_idx]
            predicted_ratings = np.dot(user_profile, self.item_factors.T)
            
            # Get items user hasn't rated yet
            user_rated = self.user_item_matrix.loc[user_id]
            unrated_mask = user_rated == 0
            
            # Get top recommendations
            unrated_indices = np.where(unrated_mask)[0]
            unrated_scores = predicted_ratings[unrated_indices]
            
            top_indices = unrated_indices[np.argsort(unrated_scores)[::-1][:n_recommendations]]
            
            recommendations = []
            for idx in top_indices:
                movie_id = self.movie_ids[idx]
                score = float(predicted_ratings[idx])
                recommendations.append((movie_id, score))
            
            return recommendations
        except Exception as e:
            logger.error(f"Error getting collaborative filtering recommendations: {e}")
            return []
    
    def save(self, path: Path):
        """Save model to disk"""
        try:
            with open(path, 'wb') as f:
                pickle.dump(self, f)
            logger.info(f"Collaborative Filtering model saved to {path}")
        except Exception as e:
            logger.error(f"Error saving model: {e}")
    
    @staticmethod
    def load(path: Path):
        """Load model from disk"""
        try:
            with open(path, 'rb') as f:
                model = pickle.load(f)
            logger.info(f"Collaborative Filtering model loaded from {path}")
            return model
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return None
