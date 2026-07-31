"""
Reviews Router - CRUD operations for reviews
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.models.database import Review, Restaurant, User, UserRole
from app.schemas import ReviewCreate, ReviewUpdate, ReviewResponse
from app.utils.auth import get_current_user
from ml_module.predictor import SentimentAnalyzer

router = APIRouter()
sentiment_analyzer = SentimentAnalyzer()


@router.post("/", response_model=ReviewResponse)
async def create_review(
    review_data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new review for a restaurant"""
    
    # Check if restaurant exists
    restaurant = db.query(Restaurant).filter(Restaurant.id == review_data.restaurant_id).first()
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    # Check if user already reviewed this restaurant
    existing = db.query(Review).filter(
        Review.user_id == current_user.id,
        Review.restaurant_id == review_data.restaurant_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already reviewed this restaurant"
        )
    
    # Analyze sentiment if review text provided
    sentiment_result = {}
    if review_data.review_text:
        sentiment_result = sentiment_analyzer.analyze_sentiment(review_data.review_text)
    
    new_review = Review(
        user_id=current_user.id,
        restaurant_id=review_data.restaurant_id,
        rating=review_data.rating,
        review_text=review_data.review_text,
        sentiment_score=sentiment_result.get('sentiment_score', 0.0),
        sentiment_label=sentiment_result.get('sentiment_label', 'neutral')
    )
    
    db.add(new_review)
    
    # Update restaurant rating
    reviews = db.query(Review).filter(Review.restaurant_id == review_data.restaurant_id).all()
    avg_rating = sum(r.rating for r in reviews) / len(reviews)
    restaurant.aggregate_rating = round(avg_rating, 2)
    restaurant.votes_count = len(reviews)
    
    db.commit()
    db.refresh(new_review)
    
    return new_review


@router.get("/{review_id}", response_model=ReviewResponse)
async def get_review(review_id: int, db: Session = Depends(get_db)):
    """Get review by ID"""
    
    review = db.query(Review).filter(Review.id == review_id).first()
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    return review


@router.put("/{review_id}", response_model=ReviewResponse)
async def update_review(
    review_id: int,
    review_data: ReviewUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update review (owner only)"""
    
    review = db.query(Review).filter(Review.id == review_id).first()
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    if review.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this review"
        )
    
    update_data = review_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(review, field, value)
    
    review.is_edited = True
    
    # Re-analyze sentiment if text changed
    if review.review_text:
        sentiment_result = sentiment_analyzer.analyze_sentiment(review.review_text)
        review.sentiment_score = sentiment_result.get('sentiment_score', 0.0)
        review.sentiment_label = sentiment_result.get('sentiment_label', 'neutral')
    
    db.commit()
    db.refresh(review)
    
    # Update restaurant rating
    restaurant = db.query(Restaurant).filter(Restaurant.id == review.restaurant_id).first()
    reviews = db.query(Review).filter(Review.restaurant_id == review.restaurant_id).all()
    avg_rating = sum(r.rating for r in reviews) / len(reviews)
    restaurant.aggregate_rating = round(avg_rating, 2)
    
    db.commit()
    
    return review


@router.delete("/{review_id}")
async def delete_review(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete review"""
    
    review = db.query(Review).filter(Review.id == review_id).first()
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    if review.user_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this review"
        )
    
    restaurant_id = review.restaurant_id
    db.delete(review)
    
    # Update restaurant rating
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if restaurant:
        reviews = db.query(Review).filter(Review.restaurant_id == restaurant_id).all()
        if reviews:
            avg_rating = sum(r.rating for r in reviews) / len(reviews)
            restaurant.aggregate_rating = round(avg_rating, 2)
            restaurant.votes_count = len(reviews)
        else:
            restaurant.aggregate_rating = 0.0
            restaurant.votes_count = 0
    
    db.commit()
    
    return {"message": "Review deleted successfully"}


@router.post("/{review_id}/like")
async def like_review(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Like a review"""
    
    review = db.query(Review).filter(Review.id == review_id).first()
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    review.likes += 1
    db.commit()
    
    return {"message": "Review liked", "likes": review.likes}


@router.post("/{review_id}/dislike")
async def dislike_review(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Dislike a review"""
    
    review = db.query(Review).filter(Review.id == review_id).first()
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    review.dislikes += 1
    db.commit()
    
    return {"message": "Review disliked", "dislikes": review.dislikes}
