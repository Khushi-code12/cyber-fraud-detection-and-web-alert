# FraudSense Backend

Enterprise-grade fraud detection API built with FastAPI.

## Quick Start

### Local Development

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Environment Setup

Create `.env`:
```
CORS_ORIGINS=http://localhost:3000
```

## API Endpoints

### Authentication
- **POST** `/signup` - Register new user
  ```json
  {"email": "user@example.com", "password": "securepass"}
  ```
- **POST** `/login` - Authenticate user
  ```json
  {"email": "user@example.com", "password": "securepass"}
  ```

### Analysis
- **POST** `/analyze` - Analyze message for fraud
  ```json
  {"text": "Message to analyze"}
  ```
  Returns:
  ```json
  {
    "id": 1,
    "score": 60,
    "risk_level": "Suspicious",
    "reasons": ["Urgency-based language detected", "Suspicious link detected"]
  }
  ```

### Health
- **GET** `/health` - Service health check

## Testing

```bash
pytest
pytest -v  # Verbose
pytest --cov=.  # With coverage
```

## Architecture

- `main.py` - FastAPI app and routing
- `models.py` - Pydantic request/response models
- `database.py` - SQLite persistence layer
- `detector.py` - Fraud detection engine (rule-based)
- `tests/test_api.py` - API tests

## Features

✅ User authentication (signup/login)  
✅ Rule-based fraud detection  
✅ Request validation with Pydantic  
✅ SQLite persistence  
✅ CORS configuration  
✅ Comprehensive API tests  
✅ Health check endpoint  
✅ Error handling with proper HTTP codes  

## Future Enhancements

- [ ] JWT token authentication
- [ ] Machine learning-based detection
- [ ] Rate limiting & throttling
- [ ] Webhooks for analysis events
- [ ] Analytics dashboard
- [ ] API key management