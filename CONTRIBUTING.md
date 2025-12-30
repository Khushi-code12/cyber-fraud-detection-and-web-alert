# Contributing to FraudSense

## Getting Started

1. Clone the repository
2. Set up virtual environment: `python -m venv venv && source venv/bin/activate` (Linux/Mac) or `python -m venv venv && venv\Scripts\activate` (Windows)
3. Install dependencies: `pip install -r backend/requirements.txt && cd fraudsense-frontend && npm install`

## Development Workflow

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
pytest  # Run tests
```

### Frontend

```bash
cd fraudsense-frontend
npm install
npm run dev
npm run lint
```

## Code Style

- **Python**: Follow PEP 8, use type hints
- **JavaScript**: Use ESLint (configured in project)
- **Comments**: Write clear docstrings for functions/classes

## Testing

- Backend: `pytest` with >80% target coverage
- Frontend: Coming soon (Jest + React Testing Library)

## Commit Messages

- Use present tense: "Add feature" not "Added feature"
- Use imperative mood: "Move cursor to..." not "Moves cursor to..."
- Keep it concise but descriptive

## Pull Requests

1. Create a feature branch: `git checkout -b feature/my-feature`
2. Make changes and commit
3. Push to your fork and create a PR
4. Ensure CI passes
5. Request review

## Issues

- Use descriptive titles
- Provide reproduction steps for bugs
- Link related PRs
