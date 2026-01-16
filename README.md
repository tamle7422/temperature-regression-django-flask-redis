# Temperature Prediction Application
A full-stack application with Django frontend and Flask backend for predicting monthly temperatures using machine learning regression.

## Features
- **Machine Learning**: Polynomial regression model for temperature prediction
- **12 Monthly Predictions**: Predicts temperatures for all 12 months
- **Redis Storage**: Stores predictions in Redis database
- **Visualization**: Matplotlib plots showing annual temperature curve
- **History Tracking**: View all previous predictions
- **Docker Containerized**: Fully containerized with Docker Compose

## Prerequisites
- Docker
- Docker Compose

## Installation & Setup
### 1. Create Project Structure
Create the directory structure and copy all files to their respective locations.

### 2. Train the Model
Before running the application, train the model:
```bash
cd backend
pip install -r requirements.txt
python train_model.py
cd ..
```

This will create `model.pkl` in the backend directory.

### 3. Build and Run with Docker
```bash
# Build and start all containers
docker-compose up --build

# Or run in detached mode
docker-compose up --build -d
```

### 4. Access the Application
- **Frontend (Django)**: http://localhost:8000
- **Backend API (Flask)**: http://localhost:5000
- **Redis**: localhost:6379

## Usage
### Generate Predictions

1. Navigate to http://localhost:8000
2. Click "Generate Predictions" button
3. View the 12 monthly temperature predictions
4. See the visualization plot showing the annual temperature curve

### View History
1. Click on the "History" tab
2. Click "Retrieve History" button
3. View all stored predictions from Redis

## API Endpoints

- `GET /predict` - Generate temperature predictions for 12 months
- `GET /history` - Retrieve all prediction history from Redis
- `GET /plot` - Generate matplotlib visualization
- `GET /health` - Health check endpoint

## Docker Commands
```bash
# Start containers
docker-compose up

# Stop containers
docker-compose down

# View logs
docker-compose logs -f

# Rebuild containers
docker-compose up --build

# Stop and remove volumes
docker-compose down -v
```

## Development
### Running Without Docker
**Backend:**
```bash
cd backend
pip install -r requirements.txt
python train_model.py
python app.py
```

**Frontend:**
```bash
cd frontend
pip install -r requirements.txt
python manage.py runserver
```

**Redis:**
```bash
redis-server
```

## Troubleshooting
**Model not found error:**
- Ensure you ran `python train_model.py` in the backend directory

**Connection refused:**
- Check that all containers are running: `docker-compose ps`
- Verify network connectivity: `docker network ls`

**Redis connection error:**
- Ensure Redis container is running
- Check REDIS_HOST and REDIS_PORT environment variables

## Project Structure
```
temperature-prediction/
├── docker-compose.yml
├── frontend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── manage.py
│   └── temp_frontend/
│       ├── __init__.py
│       ├── settings.py
│       ├── urls.py
│       ├── wsgi.py
│       └── apps/
│           └── predictions/
│               ├── __init__.py
│               ├── urls.py
│               ├── views.py
│               └── templates/
│                   ├── base.html
│                   ├── home.html
│                   └── history.html
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app.py
│   ├── train_model.py
│   └── train_data.csv
└── README.md
```

---
