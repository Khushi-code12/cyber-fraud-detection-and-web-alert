# Frontend API Documentation

## Overview

The frontend communicates with the backend via RESTful API calls. All API calls go through the centralized `utils/api.js` module for consistent error handling and logging.

## Base URL

- **Development**: `http://127.0.0.1:8000` (from `NEXT_PUBLIC_API_URL` env var)
- **Production**: Should point to deployed backend

## Endpoints

### Authentication

#### Signup
```
POST /signup
Content-Type: application/json

Request:
{
  "email": "user@example.com",
  "password": "securePassword"
}

Response (200):
{
  "success": true,
  "message": "User created successfully"
}

Error (409):
{
  "success": false,
  "message": "User already exists"
}

Error (422):
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "invalid email format",
      "type": "value_error.email"
    }
  ]
}
```

#### Login
```
POST /login
Content-Type: application/json

Request:
{
  "email": "user@example.com",
  "password": "securePassword"
}

Response (200):
{
  "success": true,
  "email": "user@example.com",
  "message": "Login successful"
}

Error (401):
{
  "success": false,
  "message": "Invalid credentials"
}
```

### Analysis

#### Analyze Message
```
POST /analyze
Content-Type: application/json

Request:
{
  "text": "Click here now to win $1000!"
}

Response (200):
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "score": 85,
  "risk_level": "High Risk",
  "reasons": [
    "contains urgency words",
    "contains reward language",
    "suspicious link indicators"
  ]
}

Error (422):
{
  "detail": [
    {
      "loc": ["body", "text"],
      "msg": "ensure this value has at most 1000 characters",
      "type": "value_error.string.max_length"
    }
  ]
}
```

### Health Check

#### Check API Status
```
GET /health

Response (200):
{
  "status": "ok"
}
```

## Using API Functions

### Example: Signup
```jsx
import { signup } from '@/utils/api';

const handleSignup = async (email, password) => {
  try {
    const result = await signup(email, password);
    console.log(result); // { success: true, message: "..." }
  } catch (error) {
    console.error(error.message); // Error message from server
  }
};
```

### Example: Login
```jsx
import { login } from '@/utils/api';

const handleLogin = async (email, password) => {
  try {
    const result = await login(email, password);
    // Store email/token somewhere
    localStorage.setItem('email', result.email);
  } catch (error) {
    console.error(error.message);
  }
};
```

### Example: Analyze
```jsx
import { analyze } from '@/utils/api';

const handleAnalyze = async (text) => {
  try {
    const result = await analyze(text);
    console.log(`Risk Score: ${result.score}`);
    console.log(`Risk Level: ${result.risk_level}`);
    console.log(`Reasons: ${result.reasons.join(', ')}`);
  } catch (error) {
    console.error(error.message);
  }
};
```

### Example: Using Custom API Call
```jsx
import { apiCall } from '@/utils/api';

const customCall = async () => {
  try {
    const result = await apiCall('/custom-endpoint', 'POST', {
      data: 'value'
    });
    return result;
  } catch (error) {
    console.error('API Error:', error);
  }
};
```

## Error Handling

All API calls throw errors with descriptive messages. Errors are caught in `utils/api.js` and include:

- **Network errors**: "Network error. Check your connection."
- **Invalid JSON**: "Invalid response from server"
- **API errors**: Server's error message or generic "Request failed"
- **Missing endpoint**: "Network error. Check your connection."

### Error Response Format
```jsx
try {
  await signup(email, password);
} catch (error) {
  console.error(error.message); // String message to display to user
}
```

## Using Hooks

### useApi Hook
```jsx
import { useApi } from '@/hooks/useApi';

function MyComponent() {
  const { loading, error, call } = useApi();

  const handleClick = async () => {
    const result = await call(analyze, messageText);
    // Use result
  };

  return (
    <div>
      {loading && <p>Loading...</p>}
      {error && <p>Error: {error}</p>}
      <button onClick={handleClick} disabled={loading}>
        Analyze
      </button>
    </div>
  );
}
```

### useAuth Hook
```jsx
import { useAuth } from '@/hooks/useApi';

function AuthComponent() {
  const { isAuthenticated, user, login, logout } = useAuth();

  return (
    <div>
      {isAuthenticated ? (
        <>
          <p>Welcome, {user}</p>
          <button onClick={logout}>Logout</button>
        </>
      ) : (
        <p>Not logged in</p>
      )}
    </div>
  );
}
```

## Validation

Frontend validates inputs before sending to API. Validation rules:

- **Email**: Must match pattern `^[^\s@]+@[^\s@]+\.[^\s@]+$`
- **Password**: Minimum 6 characters
- **Message**: 3-1000 characters

Invalid inputs prevent API call and show error message to user.

## Environment Variables

**NEXT_PUBLIC_API_URL**
- Base URL for API calls
- Default: `http://127.0.0.1:8000`
- Set in `.env.local` or `.env`

## Rate Limiting

Currently not implemented. Consider adding:
- Client-side: Debounce rapid API calls
- Server-side: Implement rate limiting headers

## Caching

Currently not implemented. Consider adding:
- Cache analysis results by message hash
- Implement SWR (stale-while-revalidate) pattern

## Testing

Mock API calls in tests:
```jsx
jest.mock('@/utils/api', () => ({
  analyze: jest.fn(async () => ({
    score: 50,
    risk_level: 'Suspicious',
    reasons: []
  }))
}));
```

See `__tests__/integration.test.js` for examples.
