# FraudSense 🛡️

Real-time fraud detection system with modern web UI and AI-powered analysis.

## Overview

FraudSense is a full-stack application for detecting fraudulent messages and communications. It combines:
- **Backend**: FastAPI microservice with rule-based detection
- **Frontend**: Interactive Next.js dashboard
- **Database**: SQLite for user & analysis persistence

## Features

### 🎯 Core Features
- ✅ User authentication (signup/login)
- ✅ Real-time fraud message analysis
- ✅ Risk scoring (0-100 scale)
- ✅ Detailed fraud indicators
- ✅ Analysis history tracking
- ✅ Black & orange interactive UI
- ✅ Responsive design

### 🔧 Technical Highlights
- FastAPI with Pydantic validation
- Next.js 16+ with Turbopack
- SQLite with password hashing
- CORS & environment configuration
- Comprehensive test coverage
- GitHub Actions CI/CD
- Docker support

## Quick Start

### Without Docker

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd fraudsense-frontend
npm install
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000 npm run dev
```

Then visit `http://localhost:3000`

### With Docker

```bash
docker-compose up --build
```

Access:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000

## Project Structure

```
fraud/
├── backend/
│   ├── main.py           # FastAPI app
│   ├── models.py         # Pydantic schemas
│   ├── database.py       # SQLite layer
│   ├── detector.py       # Fraud detection engine
│   ├── tests/            # Test suite
│   ├── requirements.txt
│   ├── Dockerfile
│   └── README.md
├── fraudsense-frontend/
│   ├── app/
│   │   ├── page.js       # Login/signup
│   │   ├── dashboard/    # Analysis UI
│   │   └── globals.css   # Black & orange theme
│   ├── package.json
│   ├── Dockerfile
│   └── README.md
├── .github/workflows/    # CI/CD
├── docker-compose.yml
└── README.md
```

## API Documentation

Visit `http://localhost:8000/docs` (Swagger UI) when running the backend.

### Key Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/signup` | Register user |
| POST | `/login` | Authenticate |
| POST | `/analyze` | Detect fraud |
| GET | `/health` | Health check |

## Development

### Testing

```bash
cd backend
pytest                    # Run all tests
pytest -v               # Verbose
pytest --cov=.          # With coverage
```

### Code Quality

```bash
# Backend
cd backend && pip install pylint && pylint *.py

# Frontend
cd fraudsense-frontend && npm run lint
```

## Environment Variables

### Backend (`.env`)
```
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

### Frontend (`.env.local`)
```
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## Roadmap

- [ ] JWT authentication
- [ ] ML-based detection models
- [ ] Admin dashboard & analytics
- [ ] Webhooks & integrations
- [ ] Rate limiting
- [ ] SMS/Email API integration
- [ ] Mobile app
- [ ] Multi-language support

## License

MIT License - See LICENSE file

## Support

- 📖 [Backend README](backend/README.md)
- 📖 [Frontend README](fraudsense-frontend/README.md)
- 🐛 [Report Issues](../../issues)
- 💬 [Discussions](../../discussions)

---

Built with ❤️ for fraud prevention
