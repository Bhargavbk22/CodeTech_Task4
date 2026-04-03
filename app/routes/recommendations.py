"""
API routes for recommendations
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import logging

from app.services import get_recommendation_service
from app.routes.schemas import (
    UserRecommendationsResponse,
    SimilarItemsResponse,
    MovieRecommendation,
    TrainRequest,
    TrainResponse,
    HealthResponse
)
from app.config import settings

router = APIRouter(prefix=settings.API_PREFIX, tags=["recommendations"])
logger = logging.getLogger(__name__)


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    """
    service = get_recommendation_service()
    return HealthResponse(
        status="healthy",
        models_trained=service.is_trained,
        message="API is running"
    )


@router.post("/train", response_model=TrainResponse)
async def train_models(request: Optional[TrainRequest] = None):
    """
    Train or retrain the recommendation models
    """
    try:
        service = get_recommendation_service()
        
        # Clear cache if retraining
        if request and request.retrain:
            service.clear_cache()
        
        success = service.train_models()
        
        if success:
            return TrainResponse(
                success=True,
                message="Models trained successfully"
            )
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to train models"
            )
    except Exception as e:
        logger.error(f"Error training models: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error training models: {str(e)}"
        )


@router.get("/recommend/{user_id}", response_model=UserRecommendationsResponse)
async def get_recommendations(
    user_id: int,
    method: str = Query("hybrid", regex="^(content|collaborative|hybrid)$"),
    n: int = Query(10, ge=1, le=100)
):
    """
    Get personalized recommendations for a user
    
    Args:
        user_id: ID of the user
        method: Recommendation method ('content', 'collaborative', or 'hybrid')
        n: Number of recommendations (1-100)
    
    Returns:
        List of recommended movies
    """
    try:
        service = get_recommendation_service()
        
        if not service.is_trained:
            raise HTTPException(
                status_code=400,
                detail="Models not trained yet. Please call /train endpoint first"
            )
        
        recommendations = service.get_user_recommendations(user_id, method, n)
        
        return UserRecommendationsResponse(
            userId=user_id,
            method=method,
            count=len(recommendations),
            recommendations=[
                MovieRecommendation(**rec) for rec in recommendations
            ]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error getting recommendations: {str(e)}"
        )


@router.get("/similar/{item_id}", response_model=SimilarItemsResponse)
async def get_similar_items(
    item_id: int,
    n: int = Query(10, ge=1, le=100)
):
    """
    Get items similar to a given item using content-based filtering
    
    Args:
        item_id: ID of the item (movie)
        n: Number of similar items (1-100)
    
    Returns:
        List of similar items
    """
    try:
        service = get_recommendation_service()
        
        if not service.content_model:
            raise HTTPException(
                status_code=400,
                detail="Content model not trained yet. Please call /train endpoint first"
            )
        
        similar_items = service.get_similar_items(item_id, n)
        
        return SimilarItemsResponse(
            itemId=item_id,
            count=len(similar_items),
            similarItems=[
                MovieRecommendation(**item) for item in similar_items
            ]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting similar items: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error getting similar items: {str(e)}"
        )


@router.post("/clear-cache")
async def clear_cache():
    """Clear recommendation cache"""
    try:
        service = get_recommendation_service()
        service.clear_cache()
        return {"message": "Cache cleared successfully"}
    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error clearing cache: {str(e)}"
        )
