"""
Pydantic schemas for API requests and responses
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class MovieRecommendation(BaseModel):
    """Movie recommendation response"""
    movieId: int
    title: str
    genres: str
    score: float = Field(..., ge=0, le=1)


class UserRecommendationsResponse(BaseModel):
    """Response for user recommendations"""
    userId: int
    method: str
    count: int
    recommendations: List[MovieRecommendation]


class SimilarItemsResponse(BaseModel):
    """Response for similar items"""
    itemId: int
    count: int
    similarItems: List[MovieRecommendation]


class TrainRequest(BaseModel):
    """Request to train models"""
    retrain: Optional[bool] = False


class TrainResponse(BaseModel):
    """Response for training"""
    success: bool
    message: str


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    models_trained: bool
    message: str


class ErrorResponse(BaseModel):
    """Error response"""
    error: str
    message: str
    status_code: int
