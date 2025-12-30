# FraudSense Deployment Guide

Complete guide for deploying FraudSense with all enhancements including JWT authentication, rate limiting, email notifications, analytics, and monitoring.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Environment Variables](#environment-variables)
3. [Database Setup](#database-setup)
4. [Local Development](#local-development)
5. [Production Deployment](#production-deployment)
6. [Email Service Configuration](#email-service-configuration)
7. [Monitoring Setup](#monitoring-setup)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software

- **Python 3.11+** (for backend)
- **Node.js 20+** (for frontend)
- **Docker & Docker Compose** (for containerized deployment)
- **PostgreSQL 14+** (recommended for production)
- **Redis 7+** (for caching and rate limiting)
- **Git** (for version control)

### System Requirements

- **Minimum**: 2GB RAM, 2 CPU cores
- **Recommended**: 4GB RAM, 4 CPU cores
- **Storage**: 10GB for database and logs

### Accounts Required

- Email service account (SendGrid, Mailgun, or SMTP)
- Cloud hosting account (AWS, Heroku, DigitalOcean, etc.)
- Domain name (for production)

---

## Environment Variables

### Backend Environment Variables

Create `.env` file in the `backend/` directory:

```bash
# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/fraudsense
SQLITE_DB_PATH=./fraud.db  # For development only

# JWT Configuration
JWT_SECRET_KEY=your-super-secret-key-change-this-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com

# Email Service Configuration
EMAIL_PROVIDER=sendgrid  # Options: sendgrid, mailgun, smtp
SENDGRID_API_KEY=your-sendgrid-api-key
MAILGUN_API_KEY=your-mailgun-api-key
MAILGUN_DOMAIN=your-mailgun-domain.com
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=noreply@fraudsense.com

# Redis Configuration
REDIS_URL=redis://localhost:6379/0
REDIS_PASSWORD=your-redis-password

# Rate Limiting
RATE_LIMIT_REQUESTS_PER_HOUR=100
RATE_LIMIT_REQUESTS_PER_MINUTE=10

# Admin Configuration
ADMIN_EMAIL=admin@fraudsense.com
ADMIN_PASSWORD=secure-admin-password

# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/fraudsense.log

# Performance Monitoring
ENABLE_PERFORMANCE_MONITORING=true
PERFORMANCE_ALERT_THRESHOLD_MS=1000

# Environment
ENVIRONMENT=development  # Options: development, staging, production
DEBUG=false
```

### Frontend Environment Variables

Create `.env.local` file in the `fraudsense-frontend/` directory:

```bash
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_API_TIMEOUT=30000

# Feature Flags
NEXT_PUBLIC_ENABLE_ANALYTICS=true
NEXT_PUBLIC_ENABLE_EXPORT=true
NEXT_PUBLIC_ENABLE_NOTIFICATIONS=true
NEXT_PUBLIC_ENABLE_ADMIN_DASHBOARD=true

# Environment
NEXT_PUBLIC_ENVIRONMENT=development
```

### Production Environment Variables

For production, use secure secret management:

**AWS Secrets Manager:**
```bash
aws secretsmanager create-secret \
  --name fraudsense/backend/env \
  --secret-string file://backend/.env.production
```

**Heroku:**
```bash
heroku config:set JWT_SECRET_KEY=your-production-secret-key
heroku config:set DATABASE_URL=postgresql://...
heroku config:set SENDGRID_API_KEY=your-sendgrid-key
```

**Docker Secrets (Swarm):**
```bash
echo "your-secret-value" | docker secret create jwt_secret -
```

---

## Database Setup

### Development Setup (SQLite)

SQLite is used for development and is automatically created on first run:

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

The database file will be created at `backend/fraud.db`.

### Production Setup (PostgreSQL)

#### 1. Install PostgreSQL

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
```

**macOS:**
```bash
brew install postgresql
```

**Windows:**
Download from https://www.postgresql.org/download/windows/

#### 2. Create Database and User

```bash
sudo -u postgres psql

# In PostgreSQL shell:
CREATE DATABASE fraudsense;
CREATE USER fraudsense_user WITH PASSWORD 'secure_password_here';
ALTER ROLE fraudsense_user SET client_encoding TO 'utf8';
ALTER ROLE fraudsense_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE fraudsense_user SET default_transaction_deferrable TO on;
ALTER ROLE fraudsense_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE fraudsense TO fraudsense_user;
\q
```

#### 3. Run Database Migrations

```bash
cd backend
python -m alembic upgrade head
```

Or manually create tables:

```bash
psql -U fraudsense_user -d fraudsense -f schema.sql
```

#### 4. Create Indexes

```bash
psql -U fraudsense_user -d fraudsense << EOF
CREATE INDEX idx_user_id ON analyses(user_id);
CREATE INDEX idx_timestamp ON analyses(timestamp);
CREATE INDEX idx_risk_level ON analyses(risk_level);
CREATE INDEX idx_user_email ON users(email);
CREATE INDEX idx_audit_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_timestamp ON audit_logs(timestamp);
EOF
```

### Redis Setup

#### Development (Local)

```bash
# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis-server

# macOS
brew install redis
brew services start redis

# Windows (using WSL or Docker)
docker run -d -p 6379:6379 redis:latest
```

#### Production (Cloud)

**AWS ElastiCache:**
```bash
aws elasticache create-cache-cluster \
  --cache-cluster-id fraudsense-cache \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1
```

**Heroku Redis:**
```bash
heroku addons:create heroku-redis:premium-0
```

---

## Local Development

### Quick Start

**Terminal 1 - Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd fraudsense-frontend
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

**Terminal 3 - Redis (if needed):**
```bash
redis-server
```

Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Docker Compose Development

```bash
docker-compose up --build
```

Services will be available at:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

### Running Tests

```bash
cd backend
pytest
pytest -v  # Verbose
pytest --cov=.  # With coverage
```

---

## Production Deployment

### Option 1: Docker Compose (Single Server)

#### 1. Prepare Production Environment

```bash
# Clone repository
git clone https://github.com/yourusername/fraudsense.git
cd fraudsense

# Create production .env files
cp backend/.env.example backend/.env.production
cp fraudsense-frontend/.env.example fraudsense-frontend/.env.production

# Edit environment files with production values
nano backend/.env.production
nano fraudsense-frontend/.env.production
```

#### 2. Build and Deploy

```bash
# Build images
docker-compose -f docker-compose.yml build

# Start services
docker-compose -f docker-compose.yml up -d

# Verify services
docker-compose ps
docker-compose logs -f
```

#### 3. Initialize Database

```bash
docker-compose exec backend python -m alembic upgrade head
docker-compose exec backend python -c "from models import create_admin; create_admin()"
```

### Option 2: Kubernetes Deployment

#### 1. Create Kubernetes Manifests

**backend-deployment.yaml:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fraudsense-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: fraudsense-backend
  template:
    metadata:
      labels:
        app: fraudsense-backend
    spec:
      containers:
      - name: backend
        image: yourusername/fraudsense-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: fraudsense-secrets
              key: database-url
        - name: JWT_SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: fraudsense-secrets
              key: jwt-secret
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
```

#### 2. Deploy to Kubernetes

```bash
# Create secrets
kubectl create secret generic fraudsense-secrets \
  --from-literal=database-url=postgresql://... \
  --from-literal=jwt-secret=your-secret-key

# Deploy
kubectl apply -f backend-deployment.yaml
kubectl apply -f frontend-deployment.yaml
kubectl apply -f postgres-deployment.yaml
kubectl apply -f redis-deployment.yaml

# Verify deployment
kubectl get pods
kubectl logs -f deployment/fraudsense-backend
```

### Option 3: AWS Elastic Beanstalk

#### 1. Initialize Elastic Beanstalk

```bash
cd backend
eb init -p python-3.11 fraudsense-backend
eb create production
```

#### 2. Configure Environment

```bash
eb config
# Set environment variables in the configuration
```

#### 3. Deploy

```bash
eb deploy
eb open  # Open in browser
```

### Option 4: Heroku Deployment

#### 1. Create Heroku Apps

```bash
# Backend
heroku create fraudsense-backend
heroku addons:create heroku-postgresql:standard-0
heroku addons:create heroku-redis:premium-0

# Frontend
heroku create fraudsense-frontend
```

#### 2. Configure Environment Variables

```bash
# Backend
heroku config:set -a fraudsense-backend \
  JWT_SECRET_KEY=your-production-secret \
  SENDGRID_API_KEY=your-sendgrid-key \
  CORS_ORIGINS=https://fraudsense-frontend.herokuapp.com

# Frontend
heroku config:set -a fraudsense-frontend \
  NEXT_PUBLIC_API_URL=https://fraudsense-backend.herokuapp.com
```

#### 3. Deploy

```bash
# Backend
cd backend
git push heroku main:main

# Frontend
cd ../fraudsense-frontend
git push heroku main:main
```

---

## Email Service Configuration

### SendGrid Setup

#### 1. Create SendGrid Account

1. Sign up at https://sendgrid.com
2. Create API key in Settings → API Keys
3. Add sender email in Settings → Sender Authentication

#### 2. Configure Backend

```bash
# .env
EMAIL_PROVIDER=sendgrid
SENDGRID_API_KEY=SG.your-api-key-here
SMTP_FROM_EMAIL=noreply@yourdomain.com
```

#### 3. Test Email Sending

```bash
cd backend
python -c "from email_service import send_test_email; send_test_email('test@example.com')"
```

### Mailgun Setup

#### 1. Create Mailgun Account

1. Sign up at https://www.mailgun.com
2. Add domain in Domains section
3. Get API key from Account Settings

#### 2. Configure Backend

```bash
# .env
EMAIL_PROVIDER=mailgun
MAILGUN_API_KEY=your-api-key
MAILGUN_DOMAIN=mail.yourdomain.com
SMTP_FROM_EMAIL=noreply@yourdomain.com
```

### SMTP Setup (Gmail Example)

#### 1. Enable Gmail App Password

1. Go to https://myaccount.google.com/security
2. Enable 2-Step Verification
3. Create App Password for Gmail
4. Copy the 16-character password

#### 2. Configure Backend

```bash
# .env
EMAIL_PROVIDER=smtp
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
```

---

## Monitoring Setup

### Application Monitoring

#### 1. Enable Performance Monitoring

```bash
# .env
ENABLE_PERFORMANCE_MONITORING=true
PERFORMANCE_ALERT_THRESHOLD_MS=1000
```

#### 2. Access Monitoring Dashboard

```
http://localhost:8000/monitoring/metrics
```

### Log Aggregation

#### ELK Stack (Elasticsearch, Logstash, Kibana)

```bash
# Docker Compose
docker-compose -f docker-compose.elk.yml up -d

# Configure backend to send logs
# In main.py:
import logging
from pythonjsonlogger import jsonlogger

handler = logging.FileHandler('logs/fraudsense.log')
formatter = jsonlogger.JsonFormatter()
handler.setFormatter(formatter)
logger.addHandler(handler)
```

#### Datadog

```bash
# Install Datadog agent
DD_AGENT_MAJOR_VERSION=7 DD_API_KEY=your-api-key \
  DD_SITE=datadoghq.com bash -c "$(curl -L https://s3.amazonaws.com/dd-agent/scripts/install_agent.sh)"

# Configure backend
pip install ddtrace
ddtrace-run uvicorn main:app
```

### Uptime Monitoring

#### Pingdom/UptimeRobot

1. Create account at https://uptimerobot.com
2. Add monitor for https://yourdomain.com/health
3. Set alert email

### Database Monitoring

#### PostgreSQL Monitoring

```bash
# Install pgAdmin
docker run -p 5050:80 dpage/pgadmin4

# Access at http://localhost:5050
```

---

## SSL/TLS Configuration

### Let's Encrypt (Free)

#### Using Certbot

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Generate certificate
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

#### Using Docker

```bash
docker run -it --rm -v /etc/letsencrypt:/etc/letsencrypt \
  -v /var/lib/letsencrypt:/var/lib/letsencrypt \
  -p 80:80 -p 443:443 \
  certbot/certbot certonly --standalone -d yourdomain.com
```

### Nginx Configuration

```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    location / {
        proxy_pass http://frontend:3000;
    }

    location /api {
        proxy_pass http://backend:8000;
    }
}

server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

---

## Backup and Recovery

### Database Backups

#### PostgreSQL Backup

```bash
# Full backup
pg_dump -U fraudsense_user fraudsense > backup.sql

# Compressed backup
pg_dump -U fraudsense_user fraudsense | gzip > backup.sql.gz

# Restore
psql -U fraudsense_user fraudsense < backup.sql
```

#### Automated Backups

```bash
# Create backup script
cat > /usr/local/bin/backup-fraudsense.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/backups/fraudsense"
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump -U fraudsense_user fraudsense | gzip > $BACKUP_DIR/backup_$DATE.sql.gz
# Keep only last 30 days
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +30 -delete
EOF

chmod +x /usr/local/bin/backup-fraudsense.sh

# Add to crontab
crontab -e
# Add: 0 2 * * * /usr/local/bin/backup-fraudsense.sh
```

### File Backups

```bash
# Backup application files
tar -czf fraudsense-backup-$(date +%Y%m%d).tar.gz \
  backend/ fraudsense-frontend/ .env*

# Upload to S3
aws s3 cp fraudsense-backup-*.tar.gz s3://your-backup-bucket/
```

---

## Scaling

### Horizontal Scaling

#### Load Balancing with Nginx

```nginx
upstream backend {
    server backend1:8000;
    server backend2:8000;
    server backend3:8000;
}

server {
    listen 80;
    location /api {
        proxy_pass http://backend;
    }
}
```

#### Docker Swarm

```bash
docker swarm init
docker service create --replicas 3 \
  --name fraudsense-backend \
  yourusername/fraudsense-backend:latest
```

### Vertical Scaling

Increase resources in production environment:
- Increase CPU cores
- Increase RAM
- Upgrade database instance
- Increase Redis memory

---

## Troubleshooting

### Common Issues

#### 1. Database Connection Error

```
Error: could not connect to server: Connection refused
```

**Solution:**
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Check connection string
echo $DATABASE_URL

# Test connection
psql $DATABASE_URL
```

#### 2. JWT Token Errors

```
Error: Invalid token
```

**Solution:**
```bash
# Verify JWT_SECRET_KEY is set
echo $JWT_SECRET_KEY

# Check token expiration
python -c "import jwt; print(jwt.decode(token, key, algorithms=['HS256']))"
```

#### 3. Email Service Not Working

```
Error: Failed to send email
```

**Solution:**
```bash
# Test email configuration
cd backend
python -c "from email_service import send_test_email; send_test_email('test@example.com')"

# Check API keys
echo $SENDGRID_API_KEY
echo $MAILGUN_API_KEY
```

#### 4. Rate Limiting Issues

```
Error: 429 Too Many Requests
```

**Solution:**
```bash
# Check Redis connection
redis-cli ping

# Check rate limit configuration
echo $RATE_LIMIT_REQUESTS_PER_HOUR
echo $RATE_LIMIT_REQUESTS_PER_MINUTE

# Clear rate limit cache
redis-cli FLUSHDB
```

#### 5. Frontend Can't Reach Backend

```
Error: Failed to fetch from API
```

**Solution:**
```bash
# Check CORS configuration
echo $CORS_ORIGINS

# Check API URL
echo $NEXT_PUBLIC_API_URL

# Test backend health
curl http://localhost:8000/health
```

### Debug Mode

Enable debug logging:

```bash
# Backend
export LOG_LEVEL=DEBUG
export DEBUG=true

# Frontend
export NEXT_PUBLIC_DEBUG=true
```

### Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# Database health
psql $DATABASE_URL -c "SELECT 1"

# Redis health
redis-cli ping

# Frontend health
curl http://localhost:3000
```

---

## Security Checklist

- [ ] HTTPS/SSL enabled
- [ ] JWT_SECRET_KEY changed from default
- [ ] Database password is strong
- [ ] CORS_ORIGINS properly configured
- [ ] Rate limiting enabled
- [ ] Email service credentials secured
- [ ] Database backups automated
- [ ] Logs monitored for errors
- [ ] Admin credentials changed
- [ ] Environment variables not in code
- [ ] Firewall rules configured
- [ ] Regular security updates applied

---

## Support

For deployment issues, contact: support@fraudsense.com

For documentation, visit: https://docs.fraudsense.com
