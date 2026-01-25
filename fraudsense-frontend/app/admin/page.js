"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import Button from "@/components/Button";
import Badge from "@/components/Badge";
import Card from "@/components/Card";
import Alert from "@/components/Alert";
import { getAdminDashboard, getAdminUsers, getUserDetails, disableUser, resetUserPassword } from "@/utils/api";

export default function AdminDashboard() {
  const [dashboardData, setDashboardData] = useState(null);
  const [users, setUsers] = useState([]);
  const [selectedUser, setSelectedUser] = useState(null);
  const [userDetails, setUserDetails] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [actionLoading, setActionLoading] = useState(false);
  const [actionError, setActionError] = useState(null);
  const [actionSuccess, setActionSuccess] = useState(null);

  // Load dashboard data on mount
  useEffect(() => {
    loadDashboard();
  }, []);

  const loadDashboard = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getAdminDashboard();
      setDashboardData(data);
      
      // Load users list
      const usersData = await getAdminUsers(1, 20);
      setUsers(usersData.users);
      setTotalPages(usersData.total_pages);
      setCurrentPage(1);
    } catch (err) {
      setError(err.message || "Failed to load admin dashboard");
    } finally {
      setLoading(false);
    }
  };

  const loadUsers = async (page) => {
    setLoading(true);
    setError(null);
    try {
      const usersData = await getAdminUsers(page, 20);
      setUsers(usersData.users);
      setTotalPages(usersData.total_pages);
      setCurrentPage(page);
      setSelectedUser(null);
      setUserDetails(null);
    } catch (err) {
      setError(err.message || "Failed to load users");
    } finally {
      setLoading(false);
    }
  };

  const loadUserDetails = async (userId) => {
    setActionLoading(true);
    setActionError(null);
    try {
      const details = await getUserDetails(userId);
      setUserDetails(details);
      setSelectedUser(userId);
    } catch (err) {
      setActionError(err.message || "Failed to load user details");
    } finally {
      setActionLoading(false);
    }
  };

  const handleDisableUser = async (userId) => {
    if (!confirm("Are you sure you want to disable this user?")) return;
    
    setActionLoading(true);
    setActionError(null);
    setActionSuccess(null);
    try {
      const result = await disableUser(userId, "Admin action");
      setActionSuccess(result.message);
      
      // Reload user details
      await loadUserDetails(userId);
      
      // Reload users list
      await loadUsers(currentPage);
    } catch (err) {
      setActionError(err.message || "Failed to disable user");
    } finally {
      setActionLoading(false);
    }
  };

  const handleResetPassword = async (userId) => {
    const newPassword = prompt("Enter new password (min 6 characters):");
    if (!newPassword || newPassword.length < 6) {
      setActionError("Password must be at least 6 characters");
      return;
    }
    
    setActionLoading(true);
    setActionError(null);
    setActionSuccess(null);
    try {
      const result = await resetUserPassword(userId, newPassword);
      setActionSuccess(result.message);
      
      // Reload user details
      await loadUserDetails(userId);
    } catch (err) {
      setActionError(err.message || "Failed to reset password");
    } finally {
      setActionLoading(false);
    }
  };

  if (loading && !dashboardData) {
    return (
      <div style={{ minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", background: "#1a1a2e" }}>
        <p style={{ color: "#e8e8f0", fontSize: "18px" }}>Loading admin dashboard...</p>
      </div>
    );
  }

  return (
    <div style={{ minHeight: "100vh", paddingBottom: 40, background: "#1a1a2e" }}>
      {/* Header */}
      <div className="container" style={{ marginBottom: 24, marginTop: 20 }}>
        <div className="header">
          <div className="brand">
            <div className="logo" style={{ fontSize: "24px" }}>⚙️</div>
            <div>
              <div className="title" style={{ fontSize: "24px" }}>Admin Dashboard</div>
              <div className="subtitle" style={{ fontSize: "14px" }}>System management and user administration</div>
            </div>
          </div>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            <Link href="/monitoring" className="button secondary">📊 Monitoring</Link>
            <Link href="/dashboard" className="button secondary">← Back to Dashboard</Link>
          </div>
        </div>
      </div>

      {error && <div className="container" style={{ marginBottom: 16 }}><Alert type="error">{error}</Alert></div>}

      {/* System Statistics */}
      {dashboardData && (
        <div className="container" style={{ marginBottom: 24 }}>
          <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8', fontSize: "18px" }}>📊 System Statistics</h3>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 12 }}>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Total Users</p>
              <p style={{ margin: '8px 0 0 0', fontSize: 28, fontWeight: 700, color: 'var(--accent-blue)' }}>
                {dashboardData.system_stats.total_users}
              </p>
            </Card>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Total Analyses</p>
              <p style={{ margin: '8px 0 0 0', fontSize: 28, fontWeight: 700, color: 'var(--accent-blue)' }}>
                {dashboardData.system_stats.total_analyses}
              </p>
            </Card>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Fraud Detection Rate</p>
              <p style={{ margin: '8px 0 0 0', fontSize: 28, fontWeight: 700, color: 'var(--warning)' }}>
                {dashboardData.system_stats.fraud_detection_rate}%
              </p>
            </Card>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>High Risk Analyses</p>
              <p style={{ margin: '8px 0 0 0', fontSize: 28, fontWeight: 700, color: 'var(--error)' }}>
                {dashboardData.system_stats.high_risk_count}
              </p>
            </Card>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Suspicious Analyses</p>
              <p style={{ margin: '8px 0 0 0', fontSize: 28, fontWeight: 700, color: 'var(--orange)' }}>
                {dashboardData.system_stats.suspicious_count}
              </p>
            </Card>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Safe Analyses</p>
              <p style={{ margin: '8px 0 0 0', fontSize: 28, fontWeight: 700, color: 'var(--success)' }}>
                {dashboardData.system_stats.safe_count}
              </p>
            </Card>
          </div>
        </div>
      )}

      {/* System Health */}
      {dashboardData && (
        <div className="container" style={{ marginBottom: 24 }}>
          <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8', fontSize: "18px" }}>🏥 System Health</h3>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 12 }}>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Database Status</p>
              <div style={{ margin: '8px 0 0 0', display: 'flex', alignItems: 'center', gap: 8 }}>
                <span style={{ width: 12, height: 12, borderRadius: '50%', background: 'var(--success)' }}></span>
                <span style={{ fontWeight: 700, color: '#f0f0f8' }}>{dashboardData.system_health.database_status}</span>
              </div>
            </Card>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>API Status</p>
              <div style={{ margin: '8px 0 0 0', display: 'flex', alignItems: 'center', gap: 8 }}>
                <span style={{ width: 12, height: 12, borderRadius: '50%', background: 'var(--success)' }}></span>
                <span style={{ fontWeight: 700, color: '#f0f0f8' }}>{dashboardData.system_health.api_status}</span>
              </div>
            </Card>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Last Updated</p>
              <p style={{ margin: '8px 0 0 0', fontSize: 12, fontWeight: 700, color: '#f0f0f8' }}>
                {new Date(dashboardData.system_health.timestamp).toLocaleTimeString()}
              </p>
            </Card>
          </div>
        </div>
      )}

      {/* User Management */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24 }}>
        {/* Users List */}
        <div className="container">
          <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8', fontSize: "18px" }}>👥 Users List</h3>
          
          <div style={{ maxHeight: 600, overflowY: 'auto', marginBottom: 16 }}>
            {users.length > 0 ? (
              users.map(user => (
                <div
                  key={user.id}
                  onClick={() => loadUserDetails(user.id)}
                  style={{
                    padding: 12,
                    marginBottom: 10,
                    borderRadius: 8,
                    background: selectedUser === user.id ? 'rgba(59, 130, 246, 0.2)' : 'rgba(26, 26, 46, 0.5)',
                    border: selectedUser === user.id ? '1px solid rgba(59, 130, 246, 0.5)' : '1px solid var(--border)',
                    cursor: 'pointer',
                    transition: 'all 0.2s ease',
                  }}
                  onMouseEnter={(e) => e.currentTarget.style.transform = 'translateX(4px)'}
                  onMouseLeave={(e) => e.currentTarget.style.transform = 'translateX(0)'}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 }}>
                    <p style={{ margin: 0, fontSize: 13, fontWeight: 600, color: '#e8e8f0' }}>{user.email}</p>
                    {user.is_disabled && <Badge level="High Risk">Disabled</Badge>}
                  </div>
                  <p style={{ margin: '6px 0', fontSize: 11, color: 'var(--muted)' }}>
                    ID: {user.id.substring(0, 8)}...
                  </p>
                  <p style={{ margin: '6px 0', fontSize: 11, color: 'var(--muted)' }}>
                    Created: {new Date(user.created_at).toLocaleDateString()}
                  </p>
                </div>
              ))
            ) : (
              <p style={{ color: 'var(--muted)', textAlign: 'center', padding: 20 }}>No users found</p>
            )}
          </div>

          {/* Pagination */}
          <div style={{ display: 'flex', gap: 8, justifyContent: 'center', alignItems: 'center' }}>
            <Button
              onClick={() => loadUsers(currentPage - 1)}
              disabled={currentPage === 1 || loading}
              style={{ padding: '6px 12px', fontSize: '12px' }}
            >
              ← Previous
            </Button>
            <span style={{ color: '#e8e8f0', fontSize: '12px' }}>
              Page {currentPage} of {totalPages}
            </span>
            <Button
              onClick={() => loadUsers(currentPage + 1)}
              disabled={currentPage === totalPages || loading}
              style={{ padding: '6px 12px', fontSize: '12px' }}
            >
              Next →
            </Button>
          </div>
        </div>

        {/* User Details */}
        <div className="container">
          <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8', fontSize: "18px" }}>👤 User Details</h3>
          
          {actionSuccess && <Alert type="success" style={{ marginBottom: 12 }}>{actionSuccess}</Alert>}
          {actionError && <Alert type="error" style={{ marginBottom: 12 }}>{actionError}</Alert>}

          {userDetails ? (
            <div>
              <Card style={{ marginBottom: 16 }}>
                <p style={{ margin: '0 0 8px 0', fontSize: 12, color: 'var(--muted)' }}>Email</p>
                <p style={{ margin: '0 0 12px 0', fontSize: 14, fontWeight: 600, color: '#e8e8f0' }}>{userDetails.email}</p>

                <p style={{ margin: '0 0 8px 0', fontSize: 12, color: 'var(--muted)' }}>User ID</p>
                <p style={{ margin: '0 0 12px 0', fontSize: 12, fontFamily: 'monospace', color: '#e8e8f0' }}>{userDetails.id}</p>

                <p style={{ margin: '0 0 8px 0', fontSize: 12, color: 'var(--muted)' }}>Account Created</p>
                <p style={{ margin: '0 0 12px 0', fontSize: 12, color: '#e8e8f0' }}>
                  {new Date(userDetails.created_at).toLocaleString()}
                </p>

                <p style={{ margin: '0 0 8px 0', fontSize: 12, color: 'var(--muted)' }}>Status</p>
                <div style={{ marginBottom: 12 }}>
                  {userDetails.is_disabled ? (
                    <Badge level="High Risk">Disabled</Badge>
                  ) : (
                    <Badge level="Safe">Active</Badge>
                  )}
                </div>

                {userDetails.is_disabled && userDetails.disabled_at && (
                  <>
                    <p style={{ margin: '0 0 8px 0', fontSize: 12, color: 'var(--muted)' }}>Disabled At</p>
                    <p style={{ margin: '0 0 12px 0', fontSize: 12, color: '#e8e8f0' }}>
                      {new Date(userDetails.disabled_at).toLocaleString()}
                    </p>
                  </>
                )}
              </Card>

              <Card style={{ marginBottom: 16 }}>
                <p style={{ margin: '0 0 12px 0', fontSize: 13, fontWeight: 600, color: '#f0f0f8' }}>📊 Analysis Statistics</p>
                
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginBottom: 12 }}>
                  <div>
                    <p style={{ margin: '0 0 4px 0', fontSize: 11, color: 'var(--muted)' }}>Total Analyses</p>
                    <p style={{ margin: 0, fontSize: 18, fontWeight: 700, color: 'var(--accent-blue)' }}>
                      {userDetails.analysis_count}
                    </p>
                  </div>
                  <div>
                    <p style={{ margin: '0 0 4px 0', fontSize: 11, color: 'var(--muted)' }}>High Risk</p>
                    <p style={{ margin: 0, fontSize: 18, fontWeight: 700, color: 'var(--error)' }}>
                      {userDetails.high_risk_count}
                    </p>
                  </div>
                  <div>
                    <p style={{ margin: '0 0 4px 0', fontSize: 11, color: 'var(--muted)' }}>Suspicious</p>
                    <p style={{ margin: 0, fontSize: 18, fontWeight: 700, color: 'var(--orange)' }}>
                      {userDetails.suspicious_count}
                    </p>
                  </div>
                  <div>
                    <p style={{ margin: '0 0 4px 0', fontSize: 11, color: 'var(--muted)' }}>Safe</p>
                    <p style={{ margin: 0, fontSize: 18, fontWeight: 700, color: 'var(--success)' }}>
                      {userDetails.safe_count}
                    </p>
                  </div>
                </div>

                {userDetails.last_analysis_at && (
                  <p style={{ margin: 0, fontSize: 11, color: 'var(--muted)' }}>
                    Last Analysis: {new Date(userDetails.last_analysis_at).toLocaleString()}
                  </p>
                )}
              </Card>

              <div style={{ display: 'flex', gap: 8, flexDirection: 'column' }}>
                <Button
                  onClick={() => handleResetPassword(userDetails.id)}
                  disabled={actionLoading}
                  style={{
                    background: 'rgba(255, 165, 2, 0.2)',
                    border: '1px solid rgba(255, 165, 2, 0.5)',
                    color: 'var(--orange)',
                  }}
                >
                  {actionLoading ? '⏳ Processing...' : '🔑 Reset Password'}
                </Button>
                <Button
                  onClick={() => handleDisableUser(userDetails.id)}
                  disabled={actionLoading || userDetails.is_disabled}
                  style={{
                    background: 'rgba(255, 51, 51, 0.2)',
                    border: '1px solid rgba(255, 51, 51, 0.5)',
                    color: 'var(--error)',
                  }}
                >
                  {actionLoading ? '⏳ Processing...' : '🚫 Disable User'}
                </Button>
              </div>
            </div>
          ) : (
            <p style={{ color: 'var(--muted)', textAlign: 'center', padding: 40 }}>
              Select a user to view details
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
