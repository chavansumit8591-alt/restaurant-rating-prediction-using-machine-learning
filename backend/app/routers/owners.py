"""
Restaurant Owner Router - Owner-specific operations
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.models.database import User, Restaurant, Review, UserRole
from app.utils.auth import get_current_user

router = APIRouter()


@router.get("/my-restaurant")
async def get_my_restaurant(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get owner's restaurant"""
    
    if current_user.role != UserRole.RESTAURANT_OWNER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only restaurant owners can access this"
        )
    
    restaurant = db.query(Restaurant).filter(Restaurant.owner_id == current_user.id).first()
    
    if not restaurant:
        return {"message": "No restaurant registered"}
    
    return restaurant


@router.get("/analytics")
async def get_owner_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get analytics for owner's restaurant"""
    
    if current_user.role != UserRole.RESTAURANT_OWNER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only restaurant owners can access this"
        )
    
    restaurant = db.query(Restaurant).filter(Restaurant.owner_id == current_user.id).first()
    
    if not restaurant:
        return {"message": "No restaurant registered"}
    
    reviews = db.query(Review).filter(Review.restaurant_id == restaurant.id).all()
    
    total_reviews = len(reviews)
    positive = sum(1 for r in reviews if r.sentiment_label == 'positive')
    negative = sum(1 for r in reviews if r.sentiment_label == 'negative')
    neutral = sum(1 for r in reviews if r.sentiment_label == 'neutral')
    
    return {
        "restaurant_name": restaurant.name,
        "current_rating": restaurant.aggregate_rating,
        "total_votes": restaurant.votes_count,
        "total_reviews": total_reviews,
        "sentiment_distribution": {
            "positive": positive,
            "negative": negative,
            "neutral": neutral
        },
        "avg_sentiment": sum(r.sentiment_score or 0 for r in reviews) / max(total_reviews, 1)
    }
