# Restaurant Rating Prediction System

A production-ready, full-stack SaaS application that predicts restaurant ratings using Machine Learning based on customer reviews and business features.

## 🚀 Features

### Core Capabilities
- **ML-Based Rating Prediction**: Predicts restaurant ratings using advanced ML algorithms (Random Forest, Gradient Boosting, etc.)
- **Sentiment Analysis**: NLP-powered analysis of customer reviews
- **Business Analytics Dashboard**: Comprehensive insights for restaurant owners
- **Multi-Role Authentication**: Admin, Restaurant Owner, and Customer panels
- **Real-time Recommendations**: AI-powered suggestions to improve ratings

### User Roles

#### Customer
- Browse and search restaurants
- Filter by city, cuisine, price, rating
- Write and manage reviews
- Rate restaurants (1-5 stars)
- Bookmark favorite restaurants
- View predicted ratings

#### Restaurant Owner
- Register and manage restaurant profile
- View business analytics dashboard
- Sentiment analysis of reviews
- AI recommendations to improve ratings
- Monthly/yearly trend reports
- Download analytics reports

#### Admin
- Manage all users and restaurants
- Approve/reject restaurant registrations
- Upload datasets for ML training
- Retrain ML models
- Monitor system health
- View platform-wide statistics

## 🛠️ Tech Stack

### Frontend
- React 18 + TypeScript
- Vite (Build Tool)
- Tailwind CSS
- Framer Motion (Animations)
- React Router DOM
- Recharts (Data Visualization)
- Zustand (State Management)

### Backend
- FastAPI (Python)
- SQLAlchemy ORM
- PostgreSQL Database
- JWT Authentication
- Pydantic Validation

### Machine Learning
- Scikit-Learn
- Pandas & NumPy
- NLTK & TextBlob (NLP)
- Joblib (Model Persistence)

## 📁 Project Structure

```
/workspace
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/          # Config, security
│   │   ├── database/      # DB session
│   │   ├── models/        # SQLAlchemy models
│   │   ├── routers/       # API endpoints
│   │   ├── schemas/       # Pydantic schemas
│   │   └── utils/         # Helpers
│   ├── ml_module/         # ML pipeline
│   ├── main.py            # App entry
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── types/
│   ├── package.json
│   └── vite.config.ts
├── ml/
│   ├── models/
│   └── data/
└── README.md
```

## 🔧 Installation

### Prerequisites
- Node.js 18+
- Python 3.9+
- PostgreSQL 14+

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://user:pass@localhost:5432/restaurant_db"
export SECRET_KEY="your-secret-key"

# Run migrations (create tables)
python -c "from app.database.session import Base, engine; Base.metadata.create_all(bind=engine)"

# Start server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### Database Setup

```sql
CREATE DATABASE restaurant_db;
CREATE USER restaurant_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE restaurant_db TO restaurant_user;
```

## 📡 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - User login
- `POST /api/auth/forgot-password` - Request password reset
- `GET /api/auth/me` - Get current user

### Restaurants
- `GET /api/restaurants` - List all restaurants
- `GET /api/restaurants/{id}` - Get restaurant details
- `POST /api/restaurants` - Create restaurant (Owner)
- `PUT /api/restaurants/{id}` - Update restaurant
- `DELETE /api/restaurants/{id}` - Delete restaurant

### Reviews
- `POST /api/reviews` - Create review
- `GET /api/reviews/{id}` - Get review
- `PUT /api/reviews/{id}` - Update review
- `DELETE /api/reviews/{id}` - Delete review
- `POST /api/reviews/{id}/like` - Like review
- `POST /api/reviews/{id}/dislike` - Dislike review

### Predictions
- `POST /api/predictions` - Predict rating
- `GET /api/predictions/restaurant/{id}` - Get predictions
- `POST /api/predictions/batch` - Batch predictions

### Analytics
- `GET /api/analytics/restaurant/{id}` - Restaurant analytics
- `GET /api/analytics/sentiment/{id}` - Sentiment analysis
- `GET /api/analytics/dashboard/stats` - Dashboard stats
- `GET /api/analytics/city-wise` - City-wise ratings
- `GET /api/analytics/cuisine-wise` - Cuisine-wise ratings

### Admin
- `GET /api/admin/dashboard` - Admin dashboard
- `GET /api/admin/users` - All users
- `POST /api/admin/restaurants/{id}/approve` - Approve restaurant
- `POST /api/admin/dataset/upload` - Upload dataset
- `POST /api/admin/model/train` - Train ML model

## 🤖 ML Models

The system compares multiple algorithms:
1. Linear Regression
2. Decision Tree Regressor
3. Random Forest Regressor
4. Gradient Boosting Regressor

**Best model is automatically selected** based on R² score.

### Features Used
- Average cost for two
- Votes count (number of reviews)
- Online delivery availability
- Table booking availability
- City (encoded)
- Cuisine type (encoded)

## 🔒 Security Features

- Password hashing (bcrypt)
- JWT token authentication
- Role-based access control
- Input validation (Pydantic)
- CORS protection
- SQL injection prevention (SQLAlchemy ORM)
- XSS protection

## 📊 Sample Dataset Format

```csv
name,city,cuisine_type,average_cost,votes_count,online_delivery,table_booking,aggregate_rating
Restaurant A,New York,Italian,1500,250,True,True,4.2
Restaurant B,Los Angeles,Mexican,800,180,False,False,3.8
```

## 🐳 Docker Support

```bash
# Build and run with Docker Compose
docker-compose up -d

# Backend only
docker build -f backend/Dockerfile -t restaurant-backend ./backend

# Frontend only
docker build -f frontend/Dockerfile -t restaurant-frontend ./frontend
```

## 📈 Usage Examples

### Make a Prediction

```python
import requests

response = requests.post(
    "http://localhost:8000/api/predictions",
    json={
        "city": "New York",
        "cuisine_type": "Italian",
        "average_cost": 1200,
        "votes_count": 150,
        "online_delivery": True,
        "table_booking": False
    },
    headers={"Authorization": "Bearer YOUR_TOKEN"}
)

print(response.json())
# Output: {"predicted_rating": 4.1, "confidence_score": 0.85, ...}
```

### Add a Review

```python
response = requests.post(
    "http://localhost:8000/api/reviews",
    json={
        "restaurant_id": 1,
        "rating": 4.5,
        "review_text": "Great food and ambiance!"
    },
    headers={"Authorization": "Bearer YOUR_TOKEN"}
)
```

## 🎨 UI Components

- Modern glassmorphism design
- Dark mode support
- Responsive layout (mobile, tablet, desktop)
- Animated charts and transitions
- Toast notifications
- Loading states

## 📝 License

MIT License - See LICENSE file for details

## 👥 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📞 Support

For issues and questions, please open an issue on GitHub.

---

Built with ❤️ using FastAPI, React, and Machine Learning
