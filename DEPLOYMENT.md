# Deployment Guide

## Prerequisites

- Docker & Docker Compose installed
- Python 3.11+ (for local backend)
- Node.js 20+ (for local frontend)

## Local Deployment

### Development Mode

**Start Both Services:**
```bash
docker-compose up --build
```

Services will be available at:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Manual Development (Better for Development)

**Terminal 1 - Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd fraudsense-frontend
npm install
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000 npm run dev
```

## Production Deployment

### Docker Hub

```bash
# Build and push backend
docker build -t yourusername/fraudsense-backend:latest ./backend
docker push yourusername/fraudsense-backend:latest

# Build and push frontend
docker build -t yourusername/fraudsense-frontend:latest ./fraudsense-frontend
docker push yourusername/fraudsense-frontend:latest
```

### Environment Variables

Create `.env` files for production:

**Backend `.env`:**
```
CORS_ORIGINS=https://yourdomain.com,https://app.yourdomain.com
```

**Frontend `.env.production`:**
```
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

### Heroku Deployment (Example)

**Backend:**
```bash
heroku login
heroku create fraudsense-backend
heroku config:set CORS_ORIGINS=https://fraudsense-frontend.herokuapp.com
git push heroku main:main
```

**Frontend:**
```bash
heroku create fraudsense-frontend
heroku config:set NEXT_PUBLIC_API_URL=https://fraudsense-backend.herokuapp.com
git push heroku main:main
```

### AWS Deployment

**ECS + ALB:**
1. Push images to ECR
2. Create ECS task definitions
3. Configure ALB for routing
4. Set environment variables in task definitions

**Elastic Beanstalk:**
```bash
eb init -p docker fraudsense
eb create production
eb config  # Set environment variables
eb deploy
```

### Database Backups

SQLite `fraud.db` is created on first run. For production:
- Mount volume: `/app/fraud.db` in Docker
- Or use PostgreSQL (recommended for production)
- Regular automated backups

## Monitoring

### Logs

```bash
# Docker Compose
docker-compose logs -f backend
docker-compose logs -f frontend

# Specific service
docker logs -f fraudsense-backend-1
```

### Health Checks

```bash
curl http://localhost:8000/health
```

### Metrics

Add monitoring:
```python
# In main.py
from prometheus_client import Counter, Histogram

request_count = Counter('requests_total', 'Total requests')
request_duration = Histogram('request_duration_seconds', 'Request duration')
```

## Scaling

### Horizontal Scaling

```yaml
# docker-compose.yml
services:
  backend:
    deploy:
      replicas: 3
  frontend:
    deploy:
      replicas: 2
```

### Database

- Consider PostgreSQL for multi-instance setup
- Use Redis for session caching
- Add Nginx reverse proxy

## Security Checklist

- [ ] HTTPS enabled
- [ ] CORS properly configured
- [ ] Environment secrets not in code
- [ ] Database backups automated
- [ ] Rate limiting enabled
- [ ] Input validation strict
- [ ] SQL injection protections
- [ ] CSRF tokens (if needed)

## Troubleshooting

**502 Bad Gateway:**
- Check backend health: `curl http://backend:8000/health`
- Check logs: `docker-compose logs backend`

**Frontend can't reach backend:**
- Verify `NEXT_PUBLIC_API_URL` in environment
- Check CORS configuration
- Ensure both services are running

**Database locks:**
- Restart services: `docker-compose restart`
- Remove `fraud.db` if corrupted
- Use PostgreSQL for concurrent access

---

For more details, see individual service READMEs.
