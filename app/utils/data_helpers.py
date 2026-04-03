"""
Data preprocessing and utility functions
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from typing import Tuple, List
import logging

logger = logging.getLogger(__name__)


def load_dataset(movies_path: str, ratings_path: str, users_path: str = None) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Load movie, ratings, and optionally users dataset
    """
    try:
        movies_df = pd.read_csv(movies_path)
        ratings_df = pd.read_csv(ratings_path)
        users_df = pd.read_csv(users_path) if users_path and pd.io.common.file_exists(users_path) else None
        
        logger.info(f"Loaded {len(movies_df)} movies, {len(ratings_df)} ratings")
        return movies_df, ratings_df, users_df
    except Exception as e:
        logger.error(f"Error loading dataset: {e}")
        raise


def create_user_item_matrix(ratings_df: pd.DataFrame) -> pd.DataFrame:
    """
    Create a user-item interaction matrix from ratings
    """
    try:
        user_item_matrix = ratings_df.pivot_table(
            index='userId',
            columns='movieId',
            values='rating',
            fill_value=0
        )
        logger.info(f"Created user-item matrix with shape: {user_item_matrix.shape}")
        return user_item_matrix
    except Exception as e:
        logger.error(f"Error creating user-item matrix: {e}")
        raise


def normalize_ratings(ratings: np.ndarray) -> np.ndarray:
    """
    Normalize ratings to [0, 1] range
    """
    scaler = MinMaxScaler(feature_range=(0, 1))
    ratings_normalized = scaler.fit_transform(ratings.reshape(-1, 1)).flatten()
    return ratings_normalized


def get_top_n_recommendations(scores: np.ndarray, n: int = 10, exclude_indices: List[int] = None) -> List[Tuple[int, float]]:
    """
    Get top N recommendations from scores
    
    Args:
        scores: Array of recommendation scores
        n: Number of top recommendations to return
        exclude_indices: Indices to exclude from recommendations
    
    Returns:
        List of (item_index, score) tuples
    """
    if exclude_indices is None:
        exclude_indices = []
    
    # Create mask for indices to exclude
    mask = np.ones(len(scores), dtype=bool)
    mask[exclude_indices] = False
    
    # Get top N indices
    valid_scores = scores.copy()
    valid_scores[~mask] = -np.inf
    
    top_indices = np.argsort(valid_scores)[::-1][:n]
    top_scores = scores[top_indices]
    
    return list(zip(top_indices.tolist(), top_scores.tolist()))


def get_user_rated_items(user_id: int, user_item_matrix: pd.DataFrame) -> List[int]:
    """
    Get list of items rated by a user
    """
    if user_id not in user_item_matrix.index:
        return []
    
    user_ratings = user_item_matrix.loc[user_id]
    rated_items = user_ratings[user_ratings > 0].index.tolist()
    return rated_items


def calculate_similarity_score(item_scores: dict, user_history: List[int], decay_factor: float = 0.8) -> dict:
    """
    Calculate recommendation scores based on item similarity and user history
    """
    scored_items = {}
    
    for item_id, base_score in item_scores.items():
        # If user already rated this item, reduce score
        if item_id in user_history:
            scored_items[item_id] = base_score * decay_factor
        else:
            scored_items[item_id] = base_score
    
    return scored_items
