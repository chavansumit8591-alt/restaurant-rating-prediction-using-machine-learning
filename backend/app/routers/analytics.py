"""
Analytics Router - Business insights and visualizations
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any
from datetime import datetime, timedelta

from app.database.session import get_db
from app.models.database import Restaurant, Review, User, Prediction, Analytics, UserRole
from app.schemas import AnalyticsResponse, SentimentAnalysisResponse, DashboardStats
from app.utils.auth import get_current_user
from ml_module.predictor import SentimentAnalyzer
import json

router = APIRouter()
sentiment_analyzer = SentimentAnalyzer()


@router.get("/restaurant/{restaurant_id}")
async def get_restaurant_analytics(
    restaurant_id: int,
    db: Session = Depends(get_db)
):
    """Get comprehensive analytics for a restaurant"""
    
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    # Get all reviews
    reviews = db.query(Review).filter(Review.restaurant_id == restaurant_id).all()
    
    # Calculate sentiment distribution
    total_reviews = len(reviews)
    positive_reviews = sum(1 for r in reviews if r.sentiment_label == 'positive')
    negative_reviews = sum(1 for r in reviews if r.sentiment_label == 'negative')
    neutral_reviews = sum(1 for r in reviews if r.sentiment_label == 'neutral')
    
    avg_sentiment = sum(r.sentiment_score or 0 for r in reviews) / max(total_reviews, 1)
    
    # Extract keywords from review texts
    review_texts = [r.review_text for r in reviews if r.review_text]
    keywords = sentiment_analyzer.extract_keywords(review_texts, top_n=10)
    
    # Generate monthly trends
    monthly_data = {}
    for review in reviews:
        month = review.created_at.strftime('%Y-%m')
        if month not in monthly_data:
            monthly_data[month] = {'count': 0, 'avg_rating': 0, 'ratings': []}
        monthly_data[month]['count'] += 1
        monthly_data[month]['ratings'].append(review.rating)
    
    for month in monthly_data:
        ratings = monthly_data[month]['ratings']
        monthly_data[month]['avg_rating'] = round(sum(ratings) / len(ratings), 2)
        del monthly_data[month]['ratings']
    
    # Generate recommendations based on reviews
    recommendations = []
    if negative_reviews > total_reviews * 0.3:
        recommendations.append("Focus on addressing negative feedback")
    if avg_sentiment < 0:
        recommendations.append("Improve overall customer experience")
    if total_reviews < 50:
        recommendations.append("Encourage more customers to leave reviews")
    
    # Check for existing analytics
    analytics = db.query(Analytics).filter(Analytics.restaurant_id == restaurant_id).first()
    
    if not analytics:
        analytics = Analytics(
            restaurant_id=restaurant_id,
            total_reviews=total_reviews,
            positive_reviews=positive_reviews,
            negative_reviews=negative_reviews,
            neutral_reviews=neutral_reviews,
            avg_sentiment=round(avg_sentiment, 3),
            monthly_data=monthly_data,
            top_keywords=keywords,
            recommendations=recommendations
        )
        db.add(analytics)
    else:
        analytics.total_reviews = total_reviews
        analytics.positive_reviews = positive_reviews
        analytics.negative_reviews = negative_reviews
        analytics.neutral_reviews = neutral_reviews
        analytics.avg_sentiment = round(avg_sentiment, 3)
        analytics.monthly_data = monthly_data
        analytics.top_keywords = keywords
        analytics.last_updated = datetime.now()
    
    db.commit()
    db.refresh(analytics)
    
    return AnalyticsResponse(
        restaurant_id=analytics.restaurant_id,
        total_reviews=analytics.total_reviews,
        positive_reviews=analytics.positive_reviews,
        negative_reviews=analytics.negative_reviews,
        neutral_reviews=analytics.neutral_reviews,
        avg_sentiment=analytics.avg_sentiment,
        monthly_data=analytics.monthly_data,
        top_keywords=analytics.top_keywords,
        complaints=[],
        appreciations=[],
        recommendations=analytics.recommendations
    )


@router.get("/sentiment/{restaurant_id}")
async def get_sentiment_analysis(
    restaurant_id: int,
    db: Session = Depends(get_db)
):
    """Get detailed sentiment analysis for restaurant reviews"""
    
    reviews = db.query(Review).filter(Review.restaurant_id == restaurant_id).all()
    
    if not reviews:
        return SentimentAnalysisResponse(
            overall_sentiment='neutral',
            sentiment_score=0.0,
            positive_percentage=0.0,
            negative_percentage=0.0,
            neutral_percentage=100.0,
            keywords=[]
        )
    
    review_texts = [r.review_text for r in reviews if r.review_text]
    
    # Analyze all reviews
    result = sentiment_analyzer.analyze_reviews_batch(review_texts)
    keywords = sentiment_analyzer.extract_keywords(review_texts)
    
    return SentimentAnalysisResponse(
        overall_sentiment=result['overall_sentiment'],
        sentiment_score=result['sentiment_score'],
        positive_percentage=result['positive_percentage'],
        negative_percentage=result['negative_percentage'],
        neutral_percentage=result['neutral_percentage'],
        keywords=keywords
    )


@router.get("/dashboard/stats")
async def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dashboard statistics based on user role"""
    
    if current_user.role == UserRole.ADMIN:
        # Admin sees all stats
        total_users = db.query(User).count()
        total_restaurants = db.query(Restaurant).count()
        total_reviews = db.query(Review).count()
        total_predictions = db.query(Prediction).count()
        active_users = db.query(User).filter(User.is_active == True).count()
        verified_restaurants = db.query(Restaurant).filter(Restaurant.is_verified == True).count()
        pending_approvals = db.query(Restaurant).filter(Restaurant.is_approved == False).count()
        
        return DashboardStats(
            total_users=total_users,
            total_restaurants=total_restaurants,
            total_reviews=total_reviews,
            total_predictions=total_predictions,
            active_users=active_users,
            verified_restaurants=verified_restaurants,
            pending_approvals=pending_approvals
        )
    
    elif current_user.role == UserRole.RESTAURANT_OWNER:
        # Owner sees their restaurant stats
        restaurant = db.query(Restaurant).filter(Restaurant.owner_id == current_user.id).first()
        
        if not restaurant:
            return {"message": "No restaurant registered"}
        
        reviews = db.query(Review).filter(Review.restaurant_id == restaurant.id).all()
        
        return {
            "restaurant_name": restaurant.name,
            "current_rating": restaurant.aggregate_rating,
            "total_reviews": len(reviews),
            "recent_reviews": sum(1 for r in reviews if r.created_at > datetime.now() - timedelta(days=7))
        }
    
    else:
        # Customer stats
        return {
            "message": "Customer dashboard",
            "bookmarks_count": 0
        }


@router.get("/city-wise")
async def get_city_wise_ratings(db: Session = Depends(get_db)):
    """Get ratings grouped by city"""
    
    results = db.query(
        Restaurant.city,
        func.count(Restaurant.id).label('restaurant_count'),
        func.avg(Restaurant.aggregate_rating).label('avg_rating')
    ).group_by(Restaurant.city).all()
    
    return [
        {
            'city': r.city,
            'restaurant_count': r.restaurant_count,
            'avg_rating': round(float(r.avg_rating), 2) if r.avg_rating else 0
        }
        for r in results
    ]


@router.get("/cuisine-wise")
async def get_cuisine_wise_ratings(db: Session = Depends(get_db)):
    """Get ratings grouped by cuisine type"""
    
    results = db.query(
        Restaurant.cuisine_type,
        func.count(Restaurant.id).label('restaurant_count'),
        func.avg(Restaurant.aggregate_rating).label('avg_rating')
    ).group_by(Restaurant.cuisine_type).all()
    
    return [
        {
            'cuisine': r.cuisine_type,
            'restaurant_count': r.restaurant_count,
            'avg_rating': round(float(r.avg_rating), 2) if r.avg_rating else 0
        }
        for r in results
    ]


@router.get("/trending")
async def get_trending_restaurants(db: Session = Depends(get_db)):
    """Get trending restaurants based on recent reviews"""
    
    last_week = datetime.now() - timedelta(days=7)
    
    trending = db.query(
        Restaurant,
        func.count(Review.id).label('recent_reviews')
    ).join(Review).filter(
        Review.created_at >= last_week
    ).group_by(Restaurant.id).order_by(
        func.count(Review.id).desc()
    ).limit(10).all()
    
    return [
        {
            'id': r.Restaurant.id,
            'name': r.Restaurant.name,
            'city': r.Restaurant.city,
            'rating': r.Restaurant.aggregate_rating,
            'recent_reviews': r.recent_reviews
        }
        for r in trending
    ]
