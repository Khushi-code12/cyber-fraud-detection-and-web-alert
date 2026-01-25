"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import Button from "@/components/Button";
import Card from "@/components/Card";
import Alert from "@/components/Alert";
import FormField from "@/components/FormField";
import { getNotificationPreferences, updateNotificationPreferences } from "@/utils/api";

export default function NotificationsPage() {
  const [preferences, setPreferences] = useState({
    email_enabled: true,
    high_risk_alerts: true,
    daily_digest: true,
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState(null);
  const [error, setError] = useState(null);

  // Load notification preferences on mount
  useEffect(() => {
    const loadPreferences = async () => {
      try {
        const data = await getNotificationPreferences();
        setPreferences({
          email_enabled: data.email_enabled,
          high_risk_alerts: data.high_risk_alerts,
          daily_digest: data.daily_digest,
        });
      } catch (err) {
        setError("Failed to load notification preferences: " + err.message);
      } finally {
        setLoading(false);
      }
    };

    loadPreferences();
  }, []);

  const handleToggle = (key) => {
    setPreferences(prev => ({
      ...prev,
      [key]: !prev[key]
    }));
  };

  const handleSave = async () => {
    setSaving(true);
    setMessage(null);
    setError(null);

    try {
      await updateNotificationPreferences(preferences);
      setMessage({ type: 'success', text: 'Notification preferences updated successfully!' });
    } catch (err) {
      setError("Failed to update preferences: " + err.message);
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        backgroundColor: "#1a1a2e",
      }}>
        <p style={{ color: '#e8e8f0' }}>Loading preferences...</p>
      </div>
    );
  }

  return (
    <div style={{
      minHeight: "100vh",
      paddingBottom: 40,
      backgroundColor: "#1a1a2e",
      backgroundImage: "url('https://png.pngtree.com/background/20231016/original/pngtree-digital-intrusion-3d-render-of-criminal-cybercrime-picture-image_5580893.jpg')",
      backgroundSize: "cover",
      backgroundPosition: "center",
      backgroundAttachment: "fixed",
    }}>
      <div className="container" style={{ maxWidth: 600, marginTop: 40 }}>
        <div className="header">
          <div className="brand">
            <div className="logo">🔔</div>
            <div>
              <div className="title">Notification Preferences</div>
              <div className="subtitle">Manage how you receive alerts</div>
            </div>
          </div>
          <Link href="/dashboard" className="button secondary">← Back</Link>
        </div>

        {error && <Alert type="error">{error}</Alert>}
        {message && <Alert type={message.type}>{message.text}</Alert>}

        <Card style={{ marginTop: 24 }}>
          <h3 style={{ margin: '0 0 20px 0', color: '#f0f0f8' }}>Email Notifications</h3>

          <div style={{ marginBottom: 20 }}>
            <label style={{
              display: 'flex',
              alignItems: 'center',
              gap: 12,
              cursor: 'pointer',
              padding: '12px',
              borderRadius: 8,
              backgroundColor: 'rgba(59, 130, 246, 0.1)',
              border: '1px solid rgba(59, 130, 246, 0.3)',
              transition: 'all 0.2s ease',
            }}>
              <input
                type="checkbox"
                checked={preferences.email_enabled}
                onChange={() => handleToggle('email_enabled')}
                style={{ width: 20, height: 20, cursor: 'pointer' }}
              />
              <div>
                <p style={{ margin: 0, fontWeight: 600, color: '#e8e8f0' }}>
                  Enable Email Notifications
                </p>
                <p style={{ margin: '4px 0 0 0', fontSize: 13, color: 'var(--muted)' }}>
                  Receive email alerts for suspicious activity
                </p>
              </div>
            </label>
          </div>

          <div style={{ marginBottom: 20 }}>
            <label style={{
              display: 'flex',
              alignItems: 'center',
              gap: 12,
              cursor: 'pointer',
              padding: '12px',
              borderRadius: 8,
              backgroundColor: 'rgba(255, 165, 2, 0.1)',
              border: '1px solid rgba(255, 165, 2, 0.3)',
              transition: 'all 0.2s ease',
              opacity: preferences.email_enabled ? 1 : 0.5,
              pointerEvents: preferences.email_enabled ? 'auto' : 'none',
            }}>
              <input
                type="checkbox"
                checked={preferences.high_risk_alerts}
                onChange={() => handleToggle('high_risk_alerts')}
                disabled={!preferences.email_enabled}
                style={{ width: 20, height: 20, cursor: 'pointer' }}
              />
              <div>
                <p style={{ margin: 0, fontWeight: 600, color: '#e8e8f0' }}>
                  High-Risk Alerts
                </p>
                <p style={{ margin: '4px 0 0 0', fontSize: 13, color: 'var(--muted)' }}>
                  Get immediate alerts when high-risk messages are detected
                </p>
              </div>
            </label>
          </div>

          <div style={{ marginBottom: 20 }}>
            <label style={{
              display: 'flex',
              alignItems: 'center',
              gap: 12,
              cursor: 'pointer',
              padding: '12px',
              borderRadius: 8,
              backgroundColor: 'rgba(0, 208, 132, 0.1)',
              border: '1px solid rgba(0, 208, 132, 0.3)',
              transition: 'all 0.2s ease',
              opacity: preferences.email_enabled ? 1 : 0.5,
              pointerEvents: preferences.email_enabled ? 'auto' : 'none',
            }}>
              <input
                type="checkbox"
                checked={preferences.daily_digest}
                onChange={() => handleToggle('daily_digest')}
                disabled={!preferences.email_enabled}
                style={{ width: 20, height: 20, cursor: 'pointer' }}
              />
              <div>
                <p style={{ margin: 0, fontWeight: 600, color: '#e8e8f0' }}>
                  Daily Digest
                </p>
                <p style={{ margin: '4px 0 0 0', fontSize: 13, color: 'var(--muted)' }}>
                  Receive a daily summary of your analyses and threats
                </p>
              </div>
            </label>
          </div>

          <div style={{ marginTop: 24, paddingTop: 20, borderTop: '1px solid var(--border)' }}>
            <Button
              onClick={handleSave}
              disabled={saving}
              style={{ width: '100%' }}
            >
              {saving ? '💾 Saving...' : '💾 Save Preferences'}
            </Button>
          </div>
        </Card>

        <Card style={{ marginTop: 20, backgroundColor: 'rgba(59, 130, 246, 0.1)', border: '1px solid rgba(59, 130, 246, 0.3)' }}>
          <h4 style={{ margin: '0 0 12px 0', color: '#3b82f6' }}>ℹ️ About Notifications</h4>
          <ul style={{ margin: 0, paddingLeft: 20, color: 'var(--muted)', fontSize: 13 }}>
            <li style={{ marginBottom: 8 }}>
              <strong>High-Risk Alerts:</strong> Sent immediately when a message is flagged as high-risk
            </li>
            <li style={{ marginBottom: 8 }}>
              <strong>Daily Digest:</strong> Sent at 9:00 AM with a summary of your analyses from the past 24 hours
            </li>
            <li>
              <strong>Unsubscribe:</strong> You can unsubscribe from any email by clicking the link at the bottom
            </li>
          </ul>
        </Card>
      </div>
    </div>
  );
}
