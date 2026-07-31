"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    RESTAURANT_OWNER = "restaurant_owner"
    CUSTOMER = "customer"


# ==================== AUTH SCHEMAS ====================

class UserRegister(BaseModel):
    """User registration schema"""
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str
    phone: Optional[str] = None
    role: UserRole = UserRole.CUSTOMER


class UserLogin(BaseModel):
    """User login schema"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Token response schema"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user_id: int
    role: str


class ForgotPasswordRequest(BaseModel):
    """Forgot password request"""
    email: EmailStr


class OTPVerificationRequest(BaseModel):
    """OTP verification request"""
    email: EmailStr
    otp: str
    new_password: str = Field(..., min_length=8)


# ==================== USER SCHEMAS ====================

class UserResponse(BaseModel):
    """User response schema"""
    id: int
    email: str
    full_name: str
    phone: Optional[str]
    role: str
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== RESTAURANT SCHEMAS ====================

class RestaurantCreate(BaseModel):
    """Restaurant creation schema"""
    name: str
    description: Optional[str] = None
    cuisine_type: str
    city: str
    address: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    average_cost: float
    price_range: Optional[str] = "$$"
    online_delivery: bool = False
    table_booking: bool = False
    opening_hours: Optional[Dict[str, str]] = None


class RestaurantUpdate(BaseModel):
    """Restaurant update schema"""
    name: Optional[str] = None
    description: Optional[str] = None
    cuisine_type: Optional[str] = None
    city: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    average_cost: Optional[float] = None
    price_range: Optional[str] = None
    online_delivery: Optional[bool] = None
    table_booking: Optional[bool] = None
    opening_hours: Optional[Dict[str, str]] = None
    photos: Optional[List[str]] = None


class RestaurantResponse(BaseModel):
    """Restaurant response schema"""
    id: int
    owner_id: int
    name: str
    description: Optional[str]
    cuisine_type: str
    city: str
    address: str
    latitude: Optional[float]
    longitude: Optional[float]
    average_cost: float
    price_range: str
    votes_count: int
    aggregate_rating: float
    online_delivery: bool
    table_booking: bool
    is_verified: bool
    is_approved: bool
    opening_hours: Optional[Dict[str, Any]]
    photos: Optional[List[str]]
    created_at: datetime
    
    class Config:
        from_attributes = True


class RestaurantSearch(BaseModel):
    """Restaurant search parameters"""
    query: Optional[str] = None
    city: Optional[str] = None
    cuisine: Optional[str] = None
    min_rating: Optional[float] = None
    max_cost: Optional[float] = None
    online_delivery: Optional[bool] = None
    table_booking: Optional[bool] = None
    sort_by: Optional[str] = "rating"
    order: Optional[str] = "desc"
    page: int = 1
    limit: int = 20


# ==================== REVIEW SCHEMAS ====================

class ReviewCreate(BaseModel):
    """Review creation schema"""
    restaurant_id: int
    rating: float = Field(..., ge=1.0, le=5.0)
    review_text: Optional[str] = None


class ReviewUpdate(BaseModel):
    """Review update schema"""
    rating: Optional[float] = Field(None, ge=1.0, le=5.0)
    review_text: Optional[str] = None


class ReviewResponse(BaseModel):
    """Review response schema"""
    id: int
    user_id: int
    user_name: str
    restaurant_id: int
    rating: float
    review_text: Optional[str]
    sentiment_score: Optional[float]
    sentiment_label: Optional[str]
    likes: int
    dislikes: int
    is_edited: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== PREDICTION SCHEMAS ====================

class PredictionRequest(BaseModel):
    """Prediction request schema"""
    restaurant_id: Optional[int] = None
    city: str
    cuisine_type: str
    average_cost: float
    votes_count: int
    online_delivery: bool
    table_booking: bool
    review_text: Optional[str] = None


class PredictionResponse(BaseModel):
    """Prediction response schema"""
    predicted_rating: float
    confidence_score: float
    model_used: str
    important_features: Dict[str, float]
    explanation: str
    recommendation: List[str]


# ==================== ANALYTICS SCHEMAS ====================

class AnalyticsResponse(BaseModel):
    """Analytics response schema"""
    restaurant_id: int
    total_reviews: int
    positive_reviews: int
    negative_reviews: int
    neutral_reviews: int
    avg_sentiment: float
    monthly_data: Optional[Dict[str, Any]]
    top_keywords: Optional[List[str]]
    complaints: Optional[List[str]]
    appreciations: Optional[List[str]]
    recommendations: Optional[List[str]]
    
    class Config:
        from_attributes = True


class SentimentAnalysisResponse(BaseModel):
    """Sentiment analysis response"""
    overall_sentiment: str
    sentiment_score: float
    positive_percentage: float
    negative_percentage: float
    neutral_percentage: float
    keywords: List[str]


# ==================== ADMIN SCHEMAS ====================

class DashboardStats(BaseModel):
    """Admin dashboard statistics"""
    total_users: int
    total_restaurants: int
    total_reviews: int
    total_predictions: int
    active_users: int
    verified_restaurants: int
    pending_approvals: int


class ModelComparison(BaseModel):
    """ML Model comparison"""
    model_name: str
    mae: float
    rmse: float
    r2_score: float
    is_best: bool


# ==================== DATASET SCHEMAS ====================

class DatasetUploadResponse(BaseModel):
    """Dataset upload response"""
    dataset_id: int
    filename: str
    rows_count: int
    columns_count: int
    preview: List[Dict[str, Any]]
    missing_values: Dict[str, int]


# ==================== NOTIFICATION SCHEMAS ====================

class NotificationResponse(BaseModel):
    """Notification response"""
    id: int
    title: str
    message: str
    notification_type: str
    is_read: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== BOOKMARK SCHEMAS ====================

class BookmarkResponse(BaseModel):
    """Bookmark response"""
    id: int
    restaurant_id: int
    restaurant_name: str
    restaurant_city: str
    restaurant_rating: float
    created_at: datetime
