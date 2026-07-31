"""
Predictions Router - ML-based rating predictions
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.database.session import get_db
from app.models.database import Restaurant, Prediction, User, UserRole
from app.schemas import PredictionRequest, PredictionResponse
from app.utils.auth import get_current_user
from ml_module.predictor import RestaurantRatingPredictor

router = APIRouter()
predictor = RestaurantRatingPredictor(model_path="backend/ml_module/models")


@router.post("/", response_model=PredictionResponse)
async def predict_rating(
    prediction_data: PredictionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Predict restaurant rating using ML model"""
    
    # Load model if not loaded
    if not predictor.best_model:
        predictor.load_model()
    
    # Prepare features
    features = {
        'average_cost': prediction_data.average_cost,
        'votes_count': prediction_data.votes_count,
        'online_delivery': 1 if prediction_data.online_delivery else 0,
        'table_booking': 1 if prediction_data.table_booking else 0,
        'city_encoded': 0,  # Will be handled by model
        'cuisine_encoded': 0  # Will be handled by model
    }
    
    # If restaurant_id provided, get actual data
    if prediction_data.restaurant_id:
        restaurant = db.query(Restaurant).filter(
            Restaurant.id == prediction_data.restaurant_id
        ).first()
        
        if restaurant:
            features.update({
                'average_cost': restaurant.average_cost,
                'votes_count': restaurant.votes_count,
                'online_delivery': 1 if restaurant.online_delivery else 0,
                'table_booking': 1 if restaurant.table_booking else 0,
                'city_encoded': 0,  # Encoded by model
                'cuisine_encoded': 0  # Encoded by model
            })
    
    # Make prediction
    try:
        result = predictor.predict(features)
        
        # Get recommendations
        recommendations = predictor.get_recommendations(
            features, 
            result['predicted_rating']
        )
        
        # Save prediction to database
        if prediction_data.restaurant_id:
            new_prediction = Prediction(
                restaurant_id=prediction_data.restaurant_id,
                predicted_rating=result['predicted_rating'],
                confidence_score=result['confidence_score'],
                model_used=result['model_used'],
                important_features=result['important_features'],
                explanation=result['explanation']
            )
            
            db.add(new_prediction)
            db.commit()
        
        return PredictionResponse(
            predicted_rating=result['predicted_rating'],
            confidence_score=result['confidence_score'],
            model_used=result['model_used'],
            important_features=result['important_features'],
            explanation=result['explanation'],
            recommendation=recommendations
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


@router.get("/restaurant/{restaurant_id}")
async def get_restaurant_predictions(
    restaurant_id: int,
    db: Session = Depends(get_db)
):
    """Get all predictions for a restaurant"""
    
    predictions = db.query(Prediction).filter(
        Prediction.restaurant_id == restaurant_id
    ).order_by(Prediction.created_at.desc()).all()
    
    return predictions


@router.get("/latest")
async def get_latest_prediction(db: Session = Depends(get_db)):
    """Get latest prediction"""
    
    prediction = db.query(Prediction).order_by(
        Prediction.created_at.desc()
    ).first()
    
    if not prediction:
        return {"message": "No predictions available"}
    
    return prediction


@router.post("/batch")
async def batch_predict(
    restaurant_ids: List[int],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Batch prediction for multiple restaurants"""
    
    results = []
    
    for restaurant_id in restaurant_ids:
        restaurant = db.query(Restaurant).filter(
            Restaurant.id == restaurant_id
        ).first()
        
        if not restaurant:
            continue
        
        features = {
            'average_cost': restaurant.average_cost,
            'votes_count': restaurant.votes_count,
            'online_delivery': 1 if restaurant.online_delivery else 0,
            'table_booking': 1 if restaurant.table_booking else 0,
            'city_encoded': 0,
            'cuisine_encoded': 0
        }
        
        try:
            result = predictor.predict(features)
            recommendations = predictor.get_recommendations(
                features, 
                result['predicted_rating']
            )
            
            results.append({
                'restaurant_id': restaurant_id,
                'restaurant_name': restaurant.name,
                'current_rating': restaurant.aggregate_rating,
                'predicted_rating': result['predicted_rating'],
                'confidence_score': result['confidence_score'],
                'recommendations': recommendations
            })
        except Exception as e:
            results.append({
                'restaurant_id': restaurant_id,
                'error': str(e)
            })
    
    return {'predictions': results}
