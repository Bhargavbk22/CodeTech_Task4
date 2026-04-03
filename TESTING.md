# Recommendation Engine - Testing Guide

Complete guide for testing and using the Recommendation Engine API.

## Table of Contents
1. [Setup and Installation](#setup-and-installation)
2. [Training Models](#training-models)
3. [Testing with cURL](#testing-with-curl)
4. [Testing with Postman](#testing-with-postman)
5. [Testing with Python](#testing-with-python)
6. [Common Test Scenarios](#common-test-scenarios)

## Setup and Installation

### Prerequisites
- Python 3.8+
- pip
- Either cURL or Postman (for API testing)

### Installation Steps

```bash
# 1. Navigate to project directory
cd "e:\CodeTech Intenship\Task 4"

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt
```

## Training Models

### Method 1: Using Python Script
```bash
python train.py
```

**Expected Output:**
```
INFO:__main__:Initializing recommendation service...
INFO:__main__:Training models...
INFO:__main__:Starting model training...
INFO:app.services.recommendation_service:Models loaded. Content: False, CF: False
INFO:app.utils.data_helpers:Loaded 40 movies, 100 ratings
INFO:__main__:✓ Models trained successfully!
✓ Content-based model: True
✓ Collaborative filtering model: True
✓ Loaded 40 movies
✓ Loaded 100 ratings
✓ User-item matrix shape: (10, 40)
```

### Method 2: Using API
First start the server:
```bash
uvicorn app.main:app --reload
```

Then train models:
```bash
curl -X POST http://localhost:8000/api/v1/train
```

## Testing with cURL

### 1. Start the Server
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 2. Test Root Endpoint
```bash
curl http://localhost:8000/
```

**Response:**
```json
{
  "message": "Welcome to Recommendation Engine API",
  "version": "1.0.0",
  "docs": "/docs",
  "endpoints": {
    "health": "/api/v1/health",
    "train": "/api/v1/train",
    "recommend": "/api/v1/recommend/{user_id}",
    "similar": "/api/v1/similar/{item_id}"
  }
}
```

### 3. Health Check
```bash
curl http://localhost:8000/api/v1/health
```

**Response (before training):**
```json
{
  "status": "healthy",
  "models_trained": false,
  "message": "API is running"
}
```

### 4. Train Models via API
```bash
curl -X POST http://localhost:8000/api/v1/train
```

**Response:**
```json
{
  "success": true,
  "message": "Models trained successfully"
}
```

### 5. Get User Recommendations (Hybrid Method)
```bash
curl "http://localhost:8000/api/v1/recommend/1?method=hybrid&n=5"
```

**Response:**
```json
{
  "userId": 1,
  "method": "hybrid",
  "count": 5,
  "recommendations": [
    {
      "movieId": 14,
      "title": "The Matrix",
      "genres": "Action|Sci-Fi|Thriller",
      "score": 0.856
    },
    {
      "movieId": 15,
      "title": "Inception",
      "genres": "Action|Crime|Sci-Fi|Thriller",
      "score": 0.834
    },
    {
      "movieId": 20,
      "title": "Avatar",
      "genres": "Action|Adventure|Sci-Fi",
      "score": 0.812
    },
    {
      "movieId": 22,
      "title": "Iron Man",
      "genres": "Action|Adventure|Sci-Fi",
      "score": 0.789
    },
    {
      "movieId": 16,
      "title": "Interstellar",
      "genres": "Adventure|Drama|Sci-Fi",
      "score": 0.756
    }
  ]
}
```

### 6. Test Different Recommendation Methods

#### Content-Based Filtering
```bash
curl "http://localhost:8000/api/v1/recommend/1?method=content&n=5"
```

#### Collaborative Filtering
```bash
curl "http://localhost:8000/api/v1/recommend/1?method=collaborative&n=5"
```

#### Hybrid (Default)
```bash
curl "http://localhost:8000/api/v1/recommend/1?method=hybrid&n=5"
```

### 7. Get Similar Movies
```bash
curl "http://localhost:8000/api/v1/similar/1?n=5"
```

**Response:**
```json
{
  "itemId": 1,
  "count": 5,
  "similarItems": [
    {
      "movieId": 8,
      "title": "Billy Madison",
      "genres": "Comedy",
      "score": 0.456
    },
    {
      "movieId": 3,
      "title": "Grumpier Old Men",
      "genres": "Comedy|Romance",
      "score": 0.423
    },
    {
      "movieId": 2,
      "title": "Jumanji",
      "genres": "Adventure|Children|Fantasy",
      "score": 0.389
    }
  ]
}
```

### 8. Clear Cache
```bash
curl -X POST http://localhost:8000/api/v1/clear-cache
```

**Response:**
```json
{
  "message": "Cache cleared successfully"
}
```

### 9. Test with Different User IDs
```bash
# Test with user 1-10 (available users)
curl "http://localhost:8000/api/v1/recommend/1"
curl "http://localhost:8000/api/v1/recommend/2"
curl "http://localhost:8000/api/v1/recommend/5"
curl "http://localhost:8000/api/v1/recommend/10"
```

### 10. Test with Different Item IDs
```bash
# Test with movie 1-40 (available movies)
curl "http://localhost:8000/api/v1/similar/1"
curl "http://localhost:8000/api/v1/similar/14"
curl "http://localhost:8000/api/v1/similar/31"
```

## Testing with Postman

### Setup Postman

1. **Download Postman** (if not already installed)
   - Visit: https://www.postman.com/downloads/

2. **Import OpenAPI Specification**
   - Open Postman
   - Click "Import" button
   - Select "Link" tab
   - Enter: `http://localhost:8000/openapi.json`
   - Click "Continue" then "Import"

3. **Or Create Requests Manually**

### Sample Requests

#### Request 1: Health Check
```
Method: GET
URL: http://localhost:8000/api/v1/health
```

#### Request 2: Train Models
```
Method: POST
URL: http://localhost:8000/api/v1/train
Headers:
  Content-Type: application/json
Body:
  {
    "retrain": false
  }
```

#### Request 3: Get Recommendations
```
Method: GET
URL: http://localhost:8000/api/v1/recommend/1?method=hybrid&n=10
Parameters:
  method: hybrid
  n: 10
```

#### Request 4: Get Similar Items
```
Method: GET
URL: http://localhost:8000/api/v1/similar/1?n=5
Parameters:
  n: 5
```

## Testing with Python

### Create `test_api.py`:

```python
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("\n=== Testing Health Check ===")
    response = requests.get(f"{BASE_URL}/api/v1/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_train():
    """Test training endpoint"""
    print("\n=== Training Models ===")
    response = requests.post(f"{BASE_URL}/api/v1/train")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_recommendations():
    """Test recommendations endpoint"""
    print("\n=== Testing Recommendations ===")
    
    methods = ["content", "collaborative", "hybrid"]
    for method in methods:
        print(f"\n--- Method: {method} ---")
        response = requests.get(
            f"{BASE_URL}/api/v1/recommend/1",
            params={"method": method, "n": 5}
        )
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Recommendations for user 1 ({data['count']} items):")
        for rec in data['recommendations']:
            print(f"  - {rec['title']} (ID: {rec['movieId']}, Score: {rec['score']})")

def test_similar_items():
    """Test similar items endpoint"""
    print("\n=== Testing Similar Items ===")
    response = requests.get(
        f"{BASE_URL}/api/v1/similar/1",
        params={"n": 5}
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Similar to movie 1 ({data['count']} items):")
    for item in data['similarItems']:
        print(f"  - {item['title']} (ID: {item['movieId']}, Score: {item['score']})")

def test_multiple_users():
    """Test recommendations for multiple users"""
    print("\n=== Testing Multiple Users ===")
    for user_id in [1, 2, 3, 5, 10]:
        response = requests.get(
            f"{BASE_URL}/api/v1/recommend/{user_id}",
            params={"n": 3}
        )
        if response.status_code == 200:
            data = response.json()
            print(f"User {user_id}: {data['count']} recommendations")
        else:
            print(f"User {user_id}: Error {response.status_code}")

def test_cache():
    """Test caching"""
    print("\n=== Testing Cache ===")
    print("Making first request...")
    response1 = requests.get(
        f"{BASE_URL}/api/v1/recommend/1",
        params={"n": 5}
    )
    print(f"First request: {response1.status_code}")
    
    print("Making second request (should be cached)...")
    response2 = requests.get(
        f"{BASE_URL}/api/v1/recommend/1",
        params={"n": 5}
    )
    print(f"Second request: {response2.status_code}")
    
    print("Clearing cache...")
    response3 = requests.post(f"{BASE_URL}/api/v1/clear-cache")
    print(f"Cache cleared: {response3.status_code}")

if __name__ == "__main__":
    try:
        test_health()
        test_train()
        test_recommendations()
        test_similar_items()
        test_multiple_users()
        test_cache()
        print("\n✓ All tests completed successfully!")
    except Exception as e:
        print(f"\n✗ Error during testing: {e}")
```

### Run Tests:
```bash
pip install requests
python test_api.py
```

## Common Test Scenarios

### Scenario 1: Cold Start (New User)
**UserID**: 11 (not in training data)

```bash
curl "http://localhost:8000/api/v1/recommend/11?method=collaborative&n=5"
```

**Expected**: Empty or error (collaborative filtering can't handle new users)

**Solution**: Use content-based or hybrid method instead

### Scenario 2: Existing User
**UserID**: 1-10

```bash
curl "http://localhost:8000/api/v1/recommend/5?method=hybrid&n=5"
```

**Expected**: 5 recommendations with scores

### Scenario 3: Recommendation Quality
Compare recommendations from different methods:

```bash
# Content-based
curl "http://localhost:8000/api/v1/recommend/1?method=content&n=5"

# Collaborative
curl "http://localhost:8000/api/v1/recommend/1?method=collaborative&n=5"

# Hybrid
curl "http://localhost:8000/api/v1/recommend/1?method=hybrid&n=5"
```

### Scenario 4: Item Similarity
```bash
# Similar to an action movie
curl "http://localhost:8000/api/v1/similar/14"

# Similar to a drama movie
curl "http://localhost:8000/api/v1/similar/9"

# Similar to a comedy movie
curl "http://localhost:8000/api/v1/similar/3"
```

### Scenario 5: Pagination
```bash
# Get 10 recommendations
curl "http://localhost:8000/api/v1/recommend/1?n=10"

# Get 20 recommendations
curl "http://localhost:8000/api/v1/recommend/1?n=20"

# Get maximum (100)
curl "http://localhost:8000/api/v1/recommend/1?n=100"
```

## Performance Testing

### Load Test with Apache Bench
```bash
# Install Apache Bench (if not installed)
# Windows: choco install apache-httpd
# Linux: sudo apt-get install apache2-utils

# Test 1000 requests
ab -n 1000 -c 10 "http://localhost:8000/api/v1/health"

# Test recommendations endpoint
ab -n 1000 -c 10 "http://localhost:8000/api/v1/recommend/1?n=5"
```

### Load Test with Python
```python
import concurrent.futures
import requests
import time

def make_request():
    response = requests.get(
        "http://localhost:8000/api/v1/recommend/1",
        params={"n": 5}
    )
    return response.status_code

start = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(make_request) for _ in range(100)]
    results = [f.result() for f in concurrent.futures.as_completed(futures)]

end = time.time()
print(f"Completed 100 requests in {end - start:.2f} seconds")
print(f"Average time: {(end - start) / 100 * 1000:.2f}ms")
print(f"Successful: {sum(1 for r in results if r == 200)}")
```

## Debugging

### Enable Debug Logging
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Check API Logs
Start server with verbose output:
```bash
uvicorn app.main:app --log-level debug
```

### Test Unit Locally
```python
from app.services import get_recommendation_service

service = get_recommendation_service()
service.train_models()

# Test content-based
recs = service.get_user_recommendations(1, method='content', n_recommendations=5)
print(f"Content-based: {len(recs)} recommendations")

# Test collaborative
recs = service.get_user_recommendations(1, method='collaborative', n_recommendations=5)
print(f"Collaborative: {len(recs)} recommendations")
```

## Troubleshooting

### Problem: "Models not trained yet"
**Solution**:
```bash
curl -X POST http://localhost:8000/api/v1/train
```

### Problem: Port 8000 already in use
**Solution**:
```bash
# Use a different port
uvicorn app.main:app --port 8001

# Find and kill process using port 8000
# Windows: netstat -ano | findstr :8000
# Linux: lsof -i :8000
```

### Problem: Module import errors
**Solution**:
```bash
# Ensure you're in the correct directory
cd "e:\CodeTech Intenship\Task 4"

# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Problem: CSV not found
**Solution**:
```bash
# Ensure data files exist
# Check: data/movies.csv
#        data/ratings.csv

# They should exist in the data directory
```

## Success Criteria

✅ All tests passed if you see:
1. Health check returns `models_trained: false` initially
2. Training completes successfully in < 5 seconds
3. Health check returns `models_trained: true` after training
4. Recommendations are returned with scores > 0
5. Similar items are returned with scores > 0
6. Cache clearing completes successfully
7. Multiple users get different recommendations
8. No error in response status codes

## Next Steps

After successful testing:
1. Integrate with your frontend
2. Add user authentication
3. Implement database storage
4. Add more movies to dataset
5. Deploy to production server
6. Monitor API performance
7. Collect user feedback for model improvement

## Support

For issues:
1. Check server logs: Look for error messages
2. Verify data files: Check data/ directory
3. Test endpoints directly: Use provided cURL commands
4. Review code: Check app logs for exceptions
