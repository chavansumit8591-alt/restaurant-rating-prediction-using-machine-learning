"""
Database Models - SQLAlchemy ORM
Production-ready database schema
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database.session import Base


class UserRole(enum.Enum):
    """User roles"""
    ADMIN = "admin"
    RESTAURANT_OWNER = "restaurant_owner"
    CUSTOMER = "customer"


class User(Base):
    """User table for all user types"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(20))
    role = Column(Enum(UserRole), default=UserRole.CUSTOMER)
    is_verified = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    
    # Relationships
    restaurant = relationship("Restaurant", back_populates="owner", uselist=False)
    reviews = relationship("Review", back_populates="user")
    bookmarks = relationship("Bookmark", back_populates="user")
    notifications = relationship("Notification", back_populates="user")


class Restaurant(Base):
    """Restaurant table"""
    __tablename__ = "restaurants"
    
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    cuisine_type = Column(String(255))  # Comma-separated cuisines
    city = Column(String(100), index=True)
    address = Column(String(500))
    latitude = Column(Float)
    longitude = Column(Float)
    average_cost = Column(Float)  # Average cost for two
    price_range = Column(String(20))  # $, $$, $$$, $$$$
    votes_count = Column(Integer, default=0)
    aggregate_rating = Column(Float, default=0.0)
    online_delivery = Column(Boolean, default=False)
    table_booking = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    is_approved = Column(Boolean, default=False)
    opening_hours = Column(JSON)  # Store as JSON {monday: "9AM-10PM", ...}
    photos = Column(JSON)  # Array of photo URLs
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    owner = relationship("User", back_populates="restaurant")
    reviews = relationship("Review", back_populates="restaurant")
    predictions = relationship("Prediction", back_populates="restaurant")
    analytics = relationship("Analytics", back_populates="restaurant", uselist=False)


class Review(Base):
    """Customer reviews table"""
    __tablename__ = "reviews"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False)
    rating = Column(Float, nullable=False)  # 1-5 scale
    review_text = Column(Text)
    sentiment_score = Column(Float)  # -1 to 1
    sentiment_label = Column(String(20))  # positive, negative, neutral
    likes = Column(Integer, default=0)
    dislikes = Column(Integer, default=0)
    is_edited = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="reviews")
    restaurant = relationship("Restaurant", back_populates="reviews")


class Prediction(Base):
    """ML Predictions table"""
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False)
    predicted_rating = Column(Float, nullable=False)
    confidence_score = Column(Float)
    model_used = Column(String(100))
    important_features = Column(JSON)  # Feature importance as JSON
    explanation = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    restaurant = relationship("Restaurant", back_populates="predictions")


class Analytics(Base):
    """Business analytics table"""
    __tablename__ = "analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), unique=True)
    total_reviews = Column(Integer, default=0)
    positive_reviews = Column(Integer, default=0)
    negative_reviews = Column(Integer, default=0)
    neutral_reviews = Column(Integer, default=0)
    avg_sentiment = Column(Float, default=0.0)
    monthly_data = Column(JSON)  # Monthly trends
    top_keywords = Column(JSON)  # Most frequent keywords
    complaints = Column(JSON)  # Common complaints
    appreciations = Column(JSON)  # Common appreciations
    recommendations = Column(JSON)  # AI recommendations
    last_updated = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    restaurant = relationship("Restaurant", back_populates="analytics")


class Bookmark(Base):
    """Bookmarked restaurants"""
    __tablename__ = "bookmarks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="bookmarks")
    restaurant = relationship("Restaurant")


class Notification(Base):
    """User notifications"""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    notification_type = Column(String(50))  # info, warning, success, error
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="notifications")


class Dataset(Base):
    """ML Datasets table"""
    __tablename__ = "datasets"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    rows_count = Column(Integer)
    columns_count = Column(Integer)
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    is_processed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ModelPerformance(Base):
    """ML Model performance metrics"""
    __tablename__ = "model_performance"
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), nullable=False)
    mae = Column(Float)
    rmse = Column(Float)
    r2_score = Column(Float)
    accuracy = Column(Float)
    is_best = Column(Boolean, default=False)
    trained_at = Column(DateTime(timezone=True), server_default=func.now())
    model_path = Column(String(500))
