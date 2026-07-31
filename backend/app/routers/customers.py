"""
Customer Router - Customer-specific operations
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.models.database import User, Restaurant, Review, Bookmark, UserRole
from app.utils.auth import get_current_user

router = APIRouter()


@router.get("/bookmarks")
async def get_bookmarks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get customer's bookmarked restaurants"""
    
    bookmarks = db.query(Bookmark).filter(Bookmark.user_id == current_user.id).all()
    
    restaurant_ids = [b.restaurant_id for b in bookmarks]
    restaurants = db.query(Restaurant).filter(Restaurant.id.in_(restaurant_ids)).all()
    
    return [
        {
            "bookmark_id": b.id,
            "restaurant": {
                "id": r.id,
                "name": r.name,
                "city": r.city,
                "rating": r.aggregate_rating,
                "cuisine": r.cuisine_type
            }
        }
        for b, r in zip(bookmarks, restaurants)
    ]


@router.post("/bookmarks/{restaurant_id}")
async def add_bookmark(
    restaurant_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Bookmark a restaurant"""
    
    # Check if already bookmarked
    existing = db.query(Bookmark).filter(
        Bookmark.user_id == current_user.id,
        Bookmark.restaurant_id == restaurant_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Restaurant already bookmarked"
        )
    
    bookmark = Bookmark(user_id=current_user.id, restaurant_id=restaurant_id)
    db.add(bookmark)
    db.commit()
    
    return {"message": "Restaurant bookmarked"}


@router.delete("/bookmarks/{bookmark_id}")
async def remove_bookmark(
    bookmark_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove bookmark"""
    
    bookmark = db.query(Bookmark).filter(
        Bookmark.id == bookmark_id,
        Bookmark.user_id == current_user.id
    ).first()
    
    if not bookmark:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bookmark not found"
        )
    
    db.delete(bookmark)
    db.commit()
    
    return {"message": "Bookmark removed"}


@router.get("/reviews/my")
async def get_my_reviews(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get customer's own reviews"""
    
    reviews = db.query(Review).filter(Review.user_id == current_user.id).all()
    return reviews
