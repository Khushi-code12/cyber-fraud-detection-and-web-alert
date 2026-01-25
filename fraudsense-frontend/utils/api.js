const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const apiCall = async (endpoint, method = 'GET', body = null, headers = {}) => {
  const options = {
    method,
    headers: { 'Content-Type': 'application/json', ...headers },
  };

  if (body) options.body = JSON.stringify(body);

  const response = await fetch(`${API_URL}${endpoint}`, options);

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `HTTP ${response.status}`);
  }

  return response.json();
};

export const getAuthToken = () => {
  if (typeof window !== 'undefined') {
    return localStorage.getItem('auth_token');
  }
  return null;
};

export const getAuthHeaders = () => {
  const token = getAuthToken();
  if (token) {
    return { Authorization: `Bearer ${token}` };
  }
  return {};
};

export const signup = (email, password) => apiCall('/signup', 'POST', { email, password });

export const login = async (email, password) => {
  const response = await apiCall('/login', 'POST', { email, password });
  
  // Store JWT token in localStorage
  if (response.access_token) {
    localStorage.setItem('auth_token', response.access_token);
    localStorage.setItem('user', JSON.stringify(response.user));
  }
  
  return response;
};

export const logout = async () => {
  const token = getAuthToken();
  if (token) {
    try {
      await apiCall('/auth/logout', 'POST', { token }, getAuthHeaders());
    } catch (err) {
      console.error('Logout API call failed:', err);
    }
  }
  
  // Clear local storage
  localStorage.removeItem('auth_token');
  localStorage.removeItem('user');
};

export const analyze = (text) => {
  const headers = getAuthHeaders();
  return apiCall('/analyze', 'POST', { text }, headers);
};
export const health = () => apiCall('/health');

export const emergencyLockdown = async (userEmail = 'anonymous', reason = 'User reported active scam') => {
  return apiCall('/emergency-lockdown', 'POST', { user_email: userEmail, reason });
};

// Admin API functions
export const getAdminDashboard = () => {
  const headers = getAuthHeaders();
  return apiCall('/admin/dashboard', 'GET', null, headers);
};

export const getAdminUsers = (page = 1, perPage = 20) => {
  const headers = getAuthHeaders();
  return apiCall(`/admin/users?page=${page}&per_page=${perPage}`, 'GET', null, headers);
};

export const getUserDetails = (userId) => {
  const headers = getAuthHeaders();
  return apiCall(`/admin/users/${userId}`, 'GET', null, headers);
};

export const disableUser = (userId, reason) => {
  const headers = getAuthHeaders();
  return apiCall(`/admin/users/${userId}/disable`, 'POST', { reason }, headers);
};

export const resetUserPassword = (userId, newPassword) => {
  const headers = getAuthHeaders();
  return apiCall(`/admin/users/${userId}/reset-password`, 'POST', { new_password: newPassword }, headers);
};

// Analytics API functions
export const getAnalyticsTrends = (startDate, endDate, granularity = 'daily') => {
  const headers = getAuthHeaders();
  return apiCall(`/analytics/trends?start_date=${startDate}&end_date=${endDate}&granularity=${granularity}`, 'GET', null, headers);
};

export const getAnalyticsThreats = (startDate, endDate) => {
  const headers = getAuthHeaders();
  return apiCall(`/analytics/threats?start_date=${startDate}&end_date=${endDate}`, 'GET', null, headers);
};

export const generateAnalyticsReport = (startDate, endDate, format = 'pdf') => {
  const headers = getAuthHeaders();
  return apiCall(`/analytics/report?start_date=${startDate}&end_date=${endDate}&format=${format}`, 'GET', null, headers);
};

// Notification API functions
export const getNotificationPreferences = () => {
  const headers = getAuthHeaders();
  return apiCall('/notifications/preferences', 'GET', null, headers);
};

export const updateNotificationPreferences = (preferences) => {
  const headers = getAuthHeaders();
  return apiCall('/notifications/preferences', 'PUT', preferences, headers);
};

// Export API functions
export const exportAnalyses = (startDate, endDate, riskLevels, format = 'csv') => {
  const headers = getAuthHeaders();
  const riskLevelsStr = riskLevels ? riskLevels.join(',') : '';
  return apiCall(
    `/export/analyses?start_date=${startDate}&end_date=${endDate}&risk_levels=${riskLevelsStr}&format=${format}`,
    'POST',
    null,
    headers
  );
};

export const getExportSummary = (startDate, endDate, riskLevels) => {
  const headers = getAuthHeaders();
  const riskLevelsStr = riskLevels ? riskLevels.join(',') : '';
  return apiCall(
    `/export/summary?start_date=${startDate}&end_date=${endDate}&risk_levels=${riskLevelsStr}`,
    'GET',
    null,
    headers
  );
};

// Audit log API functions
export const getAuditLogs = (userId = null, action = null, startDate = null, endDate = null, page = 1, perPage = 20) => {
  const headers = getAuthHeaders();
  const params = new URLSearchParams();
  if (userId) params.append('user_id', userId);
  if (action) params.append('action', action);
  if (startDate) params.append('start_date', startDate);
  if (endDate) params.append('end_date', endDate);
  params.append('page', page);
  params.append('per_page', perPage);
  
  return apiCall(`/audit/logs?${params.toString()}`, 'GET', null, headers);
};

// Analysis history API
export const getAnalysisHistory = (page = 1, perPage = 20, startDate = null, endDate = null, riskLevels = null) => {
  const headers = getAuthHeaders();
  const params = new URLSearchParams();
  params.append('page', page);
  params.append('per_page', perPage);
  if (startDate) params.append('start_date', startDate);
  if (endDate) params.append('end_date', endDate);
  if (riskLevels) params.append('risk_levels', riskLevels.join(','));
  
  return apiCall(`/analyses/history?${params.toString()}`, 'GET', null, headers);
};

// Performance monitoring API
export const getMonitoringMetrics = (hours = 1) => {
  const headers = getAuthHeaders();
  return apiCall(`/monitoring/metrics?hours=${hours}`, 'GET', null, headers);
};


