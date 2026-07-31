"""
Machine Learning Module for Restaurant Rating Prediction
Production-ready ML pipeline with multiple models
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os
from typing import Dict, Tuple, List, Any
import json


class RestaurantRatingPredictor:
    """
    Restaurant Rating Prediction Model
    Supports multiple ML algorithms and automatic model selection
    """
    
    def __init__(self, model_path: str = "ml/models"):
        self.model_path = model_path
        self.models = {}
        self.best_model = None
        self.best_model_name = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = [
            'average_cost',
            'votes_count',
            'online_delivery',
            'table_booking',
            'city_encoded',
            'cuisine_encoded'
        ]
        
        # Create model directory if not exists
        os.makedirs(model_path, exist_ok=True)
    
    def prepare_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare data for training
        """
        # Handle missing values
        df['average_cost'] = df['average_cost'].fillna(df['average_cost'].median())
        df['votes_count'] = df['votes_count'].fillna(0)
        
        # Encode categorical variables
        if 'city' in df.columns:
            le_city = LabelEncoder()
            df['city_encoded'] = le_city.fit_transform(df['city'].astype(str))
            self.label_encoders['city'] = le_city
        
        if 'cuisine_type' in df.columns:
            le_cuisine = LabelEncoder()
            df['cuisine_encoded'] = le_cuisine.fit_transform(df['cuisine_type'].astype(str))
            self.label_encoders['cuisine'] = le_cuisine
        
        # Convert boolean to int
        if 'online_delivery' in df.columns:
            df['online_delivery'] = df['online_delivery'].astype(int)
        
        if 'table_booking' in df.columns:
            df['table_booking'] = df['table_booking'].astype(int)
        
        # Features and target
        X = df[self.feature_columns]
        y = df['aggregate_rating'] if 'aggregate_rating' in df.columns else df['rating']
        
        return X, y
    
    def train_models(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, Dict[str, float]]:
        """
        Train multiple models and compare performance
        """
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Define models
        model_configs = {
            'Linear Regression': LinearRegression(),
            'Decision Tree': DecisionTreeRegressor(max_depth=10, random_state=42),
            'Random Forest': RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42),
            'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, max_depth=5, random_state=42)
        }
        
        results = {}
        
        for name, model in model_configs.items():
            print(f"Training {name}...")
            
            # Train model
            if 'Linear' in name:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
            else:
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
            
            # Calculate metrics
            mae = mean_absolute_error(y_test, y_pred)
            rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            r2 = r2_score(y_test, y_pred)
            
            # Cross-validation
            if 'Linear' in name:
                cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='r2')
            else:
                cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='r2')
            
            results[name] = {
                'mae': mae,
                'rmse': rmse,
                'r2_score': r2,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std()
            }
            
            # Store model
            self.models[name] = model
        
        # Select best model based on R² score
        best_name = max(results, key=lambda x: results[x]['r2_score'])
        self.best_model = self.models[best_name]
        self.best_model_name = best_name
        
        print(f"\nBest Model: {best_name}")
        print(f"R² Score: {results[best_name]['r2_score']:.4f}")
        
        return results
    
    def predict(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make prediction for a single restaurant
        """
        # Prepare features
        feature_vector = pd.DataFrame([features])
        
        # Ensure all required columns exist
        for col in self.feature_columns:
            if col not in feature_vector.columns:
                feature_vector[col] = 0
        
        feature_vector = feature_vector[self.feature_columns]
        
        # Scale features
        feature_vector_scaled = self.scaler.transform(feature_vector)
        
        # Make prediction
        if 'Linear' in self.best_model_name:
            prediction = self.best_model.predict(feature_vector)[0]
        else:
            prediction = self.best_model.predict(feature_vector_scaled)[0]
        
        # Clip prediction to valid range
        prediction = np.clip(prediction, 0, 5)
        
        # Calculate confidence (based on distance from training data mean)
        confidence = self._calculate_confidence(feature_vector_scaled)
        
        # Get feature importance
        importance = self._get_feature_importance()
        
        # Generate explanation
        explanation = self._generate_explanation(features, prediction, importance)
        
        return {
            'predicted_rating': round(prediction, 2),
            'confidence_score': round(confidence, 2),
            'model_used': self.best_model_name,
            'important_features': importance,
            'explanation': explanation
        }
    
    def _calculate_confidence(self, features: np.ndarray) -> float:
        """Calculate prediction confidence"""
        # Simple confidence based on feature values being within normal range
        # In production, use more sophisticated methods
        return min(0.95, 0.7 + 0.25 * (1 - np.std(features) / 10))
    
    def _get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance from the model"""
        if hasattr(self.best_model, 'feature_importances_'):
            importances = self.best_model.feature_importances_
        elif hasattr(self.best_model, 'coef_'):
            importances = np.abs(self.best_model.coef_)
        else:
            importances = np.ones(len(self.feature_columns)) / len(self.feature_columns)
        
        return {
            feat: round(float(imp), 4) 
            for feat, imp in zip(self.feature_columns, importances)
        }
    
    def _generate_explanation(self, features: Dict, prediction: float, importance: Dict) -> str:
        """Generate human-readable explanation"""
        explanations = []
        
        # Find most important features
        sorted_importance = sorted(importance.items(), key=lambda x: x[1], reverse=True)
        top_features = sorted_importance[:3]
        
        for feat, imp in top_features:
            if 'cost' in feat.lower():
                cost = features.get('average_cost', 0)
                if cost > 1000:
                    explanations.append(f"Higher price point ({cost}) suggests premium dining")
                else:
                    explanations.append(f"Affordable pricing ({cost}) appeals to broader audience")
            
            elif 'votes' in feat.lower():
                votes = features.get('votes_count', 0)
                if votes > 1000:
                    explanations.append(f"High popularity ({votes} votes) indicates strong reputation")
                else:
                    explanations.append(f"Growing presence ({votes} votes)")
            
            elif 'delivery' in feat.lower():
                delivery = features.get('online_delivery', False)
                if delivery:
                    explanations.append("Online delivery availability increases convenience")
                else:
                    explanations.append("No online delivery may limit reach")
            
            elif 'booking' in feat.lower():
                booking = features.get('table_booking', False)
                if booking:
                    explanations.append("Table booking option enhances customer experience")
            
            elif 'city' in feat.lower():
                explanations.append(f"Location factor contributes to rating")
            
            elif 'cuisine' in feat.lower():
                explanations.append(f"Cuisine type influences customer preferences")
        
        base_explanation = f"Predicted rating of {prediction:.2f}/5.0 based on analysis. "
        return base_explanation + ". ".join(explanations[:3])
    
    def save_model(self):
        """Save trained model and encoders"""
        model_data = {
            'best_model': self.best_model,
            'best_model_name': self.best_model_name,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_columns': self.feature_columns,
            'models': self.models
        }
        
        joblib.dump(model_data, os.path.join(self.model_path, 'restaurant_model.joblib'))
        print(f"Model saved to {self.model_path}/restaurant_model.joblib")
    
    def load_model(self):
        """Load trained model"""
        model_file = os.path.join(self.model_path, 'restaurant_model.joblib')
        
        if not os.path.exists(model_file):
            print("No trained model found. Please train a model first.")
            return False
        
        model_data = joblib.load(model_file)
        self.best_model = model_data['best_model']
        self.best_model_name = model_data['best_model_name']
        self.scaler = model_data['scaler']
        self.label_encoders = model_data['label_encoders']
        self.feature_columns = model_data['feature_columns']
        self.models = model_data.get('models', {})
        
        print(f"Model loaded: {self.best_model_name}")
        return True
    
    def get_recommendations(self, features: Dict, prediction: float) -> List[str]:
        """Generate recommendations to improve rating"""
        recommendations = []
        
        if features.get('average_cost', 0) > 1500:
            recommendations.append("Consider adjusting pricing to be more competitive")
        
        if features.get('votes_count', 0) < 100:
            recommendations.append("Increase marketing efforts to gain more customer reviews")
        
        if not features.get('online_delivery', False):
            recommendations.append("Enable online delivery to reach more customers")
        
        if not features.get('table_booking', False):
            recommendations.append("Add table booking feature for better customer experience")
        
        if prediction < 3.5:
            recommendations.extend([
                "Focus on improving food quality",
                "Enhance customer service training",
                "Improve hygiene and cleanliness standards",
                "Reduce waiting time for orders"
            ])
        elif prediction < 4.0:
            recommendations.extend([
                "Maintain consistent food quality",
                "Gather and act on customer feedback",
                "Consider menu optimization"
            ])
        
        return recommendations[:5]  # Return top 5 recommendations


# NLP Module for Sentiment Analysis
class SentimentAnalyzer:
    """
    Sentiment Analysis for Customer Reviews
    """
    
    def __init__(self):
        try:
            from textblob import TextBlob
            self.textblob_available = True
        except ImportError:
            self.textblob_available = False
        
        try:
            import nltk
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            from nltk.corpus import stopwords
            from nltk.tokenize import word_tokenize
            self.stop_words = set(stopwords.words('english'))
            self.nltk_available = True
        except:
            self.nltk_available = False
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of a review"""
        if not text:
            return {
                'sentiment_score': 0.0,
                'sentiment_label': 'neutral',
                'polarity': 0.0,
                'subjectivity': 0.0
            }
        
        if self.textblob_available:
            from textblob import TextBlob
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
        else:
            # Simple keyword-based sentiment
            positive_words = ['good', 'great', 'excellent', 'amazing', 'love', 'best', 'delicious']
            negative_words = ['bad', 'terrible', 'awful', 'hate', 'worst', 'poor', 'disgusting']
            
            words = text.lower().split()
            pos_count = sum(1 for w in words if w in positive_words)
            neg_count = sum(1 for w in words if w in negative_words)
            
            total = pos_count + neg_count
            polarity = (pos_count - neg_count) / max(total, 1)
            subjectivity = 0.5
        
        # Determine label
        if polarity > 0.1:
            label = 'positive'
        elif polarity < -0.1:
            label = 'negative'
        else:
            label = 'neutral'
        
        return {
            'sentiment_score': round(polarity, 3),
            'sentiment_label': label,
            'polarity': round(polarity, 3),
            'subjectivity': round(subjectivity, 3)
        }
    
    def extract_keywords(self, texts: List[str], top_n: int = 10) -> List[str]:
        """Extract most frequent keywords from reviews"""
        if not texts or not self.nltk_available:
            return []
        
        from nltk.tokenize import word_tokenize
        
        all_words = []
        for text in texts:
            try:
                tokens = word_tokenize(text.lower())
                words = [w for w in tokens if w.isalpha() and w not in self.stop_words]
                all_words.extend(words)
            except:
                continue
        
        # Count frequencies
        from collections import Counter
        word_counts = Counter(all_words)
        
        return [word for word, count in word_counts.most_common(top_n)]
    
    def analyze_reviews_batch(self, reviews: List[str]) -> Dict[str, Any]:
        """Analyze multiple reviews"""
        results = []
        sentiments = {'positive': 0, 'negative': 0, 'neutral': 0}
        
        for review in reviews:
            result = self.analyze_sentiment(review)
            results.append(result)
            sentiments[result['sentiment_label']] += 1
        
        total = len(reviews)
        avg_score = np.mean([r['sentiment_score'] for r in results]) if results else 0
        
        return {
            'overall_sentiment': max(sentiments, key=sentiments.get),
            'sentiment_score': round(avg_score, 3),
            'positive_percentage': round(sentiments['positive'] / max(total, 1) * 100, 2),
            'negative_percentage': round(sentiments['negative'] / max(total, 1) * 100, 2),
            'neutral_percentage': round(sentiments['neutral'] / max(total, 1) * 100, 2),
            'individual_results': results
        }
