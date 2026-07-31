"""
Restaurant Router - CRUD operations for restaurants
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database.session import get_db
from app.models.database import Restaurant, User, Review, UserRole
from app.schemas import RestaurantCreate, RestaurantUpdate, RestaurantResponse, RestaurantSearch
from app.utils.auth import get_current_user, check_role

router = APIRouter()


@router.post("/", response_model=RestaurantResponse)
async def create_restaurant(
    restaurant_data: RestaurantCreate,
    current_user: User = Depends(get_current_user)
):
    """Create a new restaurant (Restaurant Owner only)"""
    
    if current_user.role != UserRole.RESTAURANT_OWNER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only restaurant owners can create restaurants"
        )
    
    # Check if user already has a restaurant
    existing = db.query(Restaurant).filter(Restaurant.owner_id == current_user.id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have a registered restaurant"
        )
    
    new_restaurant = Restaurant(
        owner_id=current_user.id,
        **restaurant_data.dict()
    )
    
    db.add(new_restaurant)
    db.commit()
    db.refresh(new_restaurant)
    
    return new_restaurant


@router.get("/", response_model=List[RestaurantResponse])
async def get_restaurants(
    skip: int = 0,
    limit: int = 20,
    city: Optional[str] = None,
    cuisine: Optional[str] = None,
    min_rating: Optional[float] = None,
    max_cost: Optional[float] = None,
    online_delivery: Optional[bool] = None,
    table_booking: Optional[bool] = None,
    sort_by: str = "rating",
    order: str = "desc",
    db: Session = Depends(get_db)
):
    """Get all restaurants with filtering and sorting"""
    
    query = db.query(Restaurant).filter(Restaurant.is_approved == True)
    
    # Apply filters
    if city:
        query = query.filter(Restaurant.city.ilike(f"%{city}%"))
    
    if cuisine:
        query = query.filter(Restaurant.cuisine_type.ilike(f"%{cuisine}%"))
    
    if min_rating:
        query = query.filter(Restaurant.aggregate_rating >= min_rating)
    
    if max_cost:
        query = query.filter(Restaurant.average_cost <= max_cost)
    
    if online_delivery is not None:
        query = query.filter(Restaurant.online_delivery == online_delivery)
    
    if table_booking is not None:
        query = query.filter(Restaurant.table_booking == table_booking)
    
    # Apply sorting
    if sort_by == "rating":
        query = query.order_by(Restaurant.aggregate_rating.desc() if order == "desc" else Restaurant.aggregate_rating.asc())
    elif sort_by == "cost":
        query = query.order_by(Restaurant.average_cost.desc() if order == "desc" else Restaurant.average_cost.asc())
    elif sort_by == "votes":
        query = query.order_by(Restaurant.votes_count.desc() if order == "desc" else Restaurant.votes_count.asc())
    elif sort_by == "name":
        query = query.order_by(Restaurant.name.asc())
    
    restaurants = query.offset(skip).limit(limit).all()
    
    return restaurants


@router.get("/search")
async def search_restaurants(
    q: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    """Search restaurants by name or cuisine"""
    
    results = db.query(Restaurant).filter(
        Restaurant.is_approved == True,
        (Restaurant.name.ilike(f"%{q}%")) | 
        (Restaurant.cuisine_type.ilike(f"%{q}%")) |
        (Restaurant.city.ilike(f"%{q}%"))
    ).limit(20).all()
    
    return results


@router.get("/{restaurant_id}", response_model=RestaurantResponse)
async def get_restaurant(restaurant_id: int, db: Session = Depends(get_db)):
    """Get restaurant by ID"""
    
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    return restaurant


@router.put("/{restaurant_id}", response_model=RestaurantResponse)
async def update_restaurant(
    restaurant_id: int,
    restaurant_data: RestaurantUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update restaurant (Owner only)"""
    
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    if restaurant.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this restaurant"
        )
    
    # Update fields
    update_data = restaurant_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(restaurant, field, value)
    
    db.commit()
    db.refresh(restaurant)
    
    return restaurant


@router.delete("/{restaurant_id}")
async def delete_restaurant(
    restaurant_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete restaurant (Admin or Owner only)"""
    
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    if restaurant.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this restaurant"
        )
    
    db.delete(restaurant)
    db.commit()
    
    return {"message": "Restaurant deleted successfully"}


@router.get("/{restaurant_id}/reviews")
async def get_restaurant_reviews(restaurant_id: int, db: Session = Depends(get_db)):
    """Get all reviews for a restaurant"""
    
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    reviews = db.query(Review).filter(Review.restaurant_id == restaurant_id).order_by(Review.created_at.desc()).all()
    
    return reviews
