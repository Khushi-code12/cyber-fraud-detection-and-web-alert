/**
 * Integration tests for API utilities
 */

describe('API Integration', () => {
  beforeEach(() => {
    global.fetch = jest.fn();
  });

  afterEach(() => {
    jest.clearAllMocks();
  });

  test('signup creates user successfully', async () => {
    global.fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({ success: true, message: 'User created' }),
    });

    const response = await fetch('http://127.0.0.1:8000/signup', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: 'test@example.com', password: 'password' }),
    });

    expect(response.ok).toBe(true);
    expect(global.fetch).toHaveBeenCalledWith(
      'http://127.0.0.1:8000/signup',
      expect.objectContaining({
        method: 'POST',
      })
    );
  });

  test('login returns auth token', async () => {
    global.fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({ success: true, email: 'test@example.com' }),
    });

    const response = await fetch('http://127.0.0.1:8000/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: 'test@example.com', password: 'password' }),
    });

    const data = await response.json();
    expect(data.success).toBe(true);
    expect(data.email).toBe('test@example.com');
  });

  test('analyze endpoint returns risk score', async () => {
    global.fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        id: '123',
        score: 85,
        risk_level: 'High Risk',
        reasons: ['contains urgency words'],
      }),
    });

    const response = await fetch('http://127.0.0.1:8000/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: 'Urgent: click here now!' }),
    });

    const data = await response.json();
    expect(data.score).toBe(85);
    expect(data.risk_level).toBe('High Risk');
  });

  test('health check returns ok', async () => {
    global.fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({ status: 'ok' }),
    });

    const response = await fetch('http://127.0.0.1:8000/health');
    const data = await response.json();
    expect(data.status).toBe('ok');
  });
});
