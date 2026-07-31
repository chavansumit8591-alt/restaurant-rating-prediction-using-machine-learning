"""
Admin Router - Admin panel operations
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.models.database import User, Restaurant, Review, UserRole, Dataset, ModelPerformance
from app.schemas import DashboardStats, ModelComparison
from app.utils.auth import get_current_user, check_role
import pandas as pd
import os
from datetime import datetime

router = APIRouter()


@router.get("/dashboard")
async def admin_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get admin dashboard statistics"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    total_users = db.query(User).count()
    total_restaurants = db.query(Restaurant).count()
    total_reviews = db.query(Review).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    verified_restaurants = db.query(Restaurant).filter(Restaurant.is_verified == True).count()
    pending_approvals = db.query(Restaurant).filter(Restaurant.is_approved == False).count()
    
    return {
        "total_users": total_users,
        "total_restaurants": total_restaurants,
        "total_reviews": total_reviews,
        "active_users": active_users,
        "verified_restaurants": verified_restaurants,
        "pending_approvals": pending_approvals
    }


@router.get("/users")
async def get_all_users(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all users (Admin only)"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@router.get("/restaurants/pending")
async def get_pending_restaurants(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get restaurants pending approval (Admin only)"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    restaurants = db.query(Restaurant).filter(Restaurant.is_approved == False).all()
    return restaurants


@router.post("/restaurants/{restaurant_id}/approve")
async def approve_restaurant(
    restaurant_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Approve a restaurant (Admin only)"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    restaurant.is_approved = True
    restaurant.is_verified = True
    db.commit()
    
    return {"message": "Restaurant approved successfully"}


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a user (Admin only)"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user.role == UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete admin users"
        )
    
    db.delete(user)
    db.commit()
    
    return {"message": "User deleted successfully"}


@router.post("/dataset/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload dataset for ML training (Admin only)"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only CSV files are supported"
        )
    
    # Save file
    upload_dir = "backend/ml_module/data"
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, file.filename)
    
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())
    
    # Read and analyze dataset
    df = pd.read_csv(file_path)
    
    # Check for missing values
    missing_values = df.isnull().sum().to_dict()
    
    # Create dataset record
    dataset = Dataset(
        filename=file.filename,
        file_path=file_path,
        rows_count=len(df),
        columns_count=len(df.columns),
        uploaded_by=current_user.id,
        is_processed=False
    )
    
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    
    return {
        "dataset_id": dataset.id,
        "filename": file.filename,
        "rows_count": len(df),
        "columns_count": len(df.columns),
        "preview": df.head(5).to_dict('records'),
        "missing_values": missing_values
    }


@router.post("/model/train")
async def train_model(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Train ML model on uploaded dataset (Admin only)"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    from ml_module.predictor import RestaurantRatingPredictor
    
    # Get latest dataset
    dataset = db.query(Dataset).order_by(Dataset.created_at.desc()).first()
    
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No dataset uploaded. Please upload a dataset first."
        )
    
    # Load and prepare data
    df = pd.read_csv(dataset.file_path)
    
    # Initialize predictor
    predictor = RestaurantRatingPredictor()
    
    # Prepare data
    X, y = predictor.prepare_data(df)
    
    # Train models
    results = predictor.train_models(X, y)
    
    # Save best model
    predictor.save_model()
    
    # Save model performance metrics
    for model_name, metrics in results.items():
        perf = ModelPerformance(
            model_name=model_name,
            mae=metrics['mae'],
            rmse=metrics['rmse'],
            r2_score=metrics['r2_score'],
            is_best=(model_name == predictor.best_model_name)
        )
        db.add(perf)
    
    db.commit()
    
    return {
        "message": "Model trained successfully",
        "best_model": predictor.best_model_name,
        "results": results
    }


@router.get("/models/comparison")
async def compare_models(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Compare trained models (Admin only)"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    models = db.query(ModelPerformance).order_by(ModelPerformance.trained_at.desc()).all()
    
    return [
        {
            "model_name": m.model_name,
            "mae": m.mae,
            "rmse": m.rmse,
            "r2_score": m.r2_score,
            "is_best": m.is_best,
            "trained_at": m.trained_at
        }
        for m in models
    ]


@router.get("/reviews/monitor")
async def monitor_reviews(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Monitor all reviews (Admin only)"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    reviews = db.query(Review).order_by(Review.created_at.desc()).offset(skip).limit(limit).all()
    
    return reviews


@router.delete("/reviews/{review_id}")
async def delete_review_admin(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete inappropriate review (Admin only)"""
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    review = db.query(Review).filter(Review.id == review_id).first()
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    db.delete(review)
    db.commit()
    
    return {"message": "Review deleted successfully"}
