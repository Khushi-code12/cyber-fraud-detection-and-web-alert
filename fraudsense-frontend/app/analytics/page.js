"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import Button from "@/components/Button";
import Card from "@/components/Card";
import Alert from "@/components/Alert";
import Badge from "@/components/Badge";
import { getAnalyticsTrends, getAnalyticsThreats, generateAnalyticsReport } from "@/utils/api";

export default function AnalyticsPage() {
  const [startDate, setStartDate] = useState(() => {
    const date = new Date();
    date.setDate(date.getDate() - 30);
    return date.toISOString().split('T')[0];
  });
  const [endDate, setEndDate] = useState(new Date().toISOString().split('T')[0]);
  const [granularity, setGranularity] = useState('daily');
  const [trends, setTrends] = useState(null);
  const [threats, setThreats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [generatingReport, setGeneratingReport] = useState(false);

  const loadAnalytics = async () => {
    setLoading(true);
    setError(null);

    try {
      const [trendsData, threatsData] = await Promise.all([
        getAnalyticsTrends(startDate, endDate, granularity),
        getAnalyticsThreats(startDate, endDate),
      ]);

      setTrends(trendsData);
      setThreats(threatsData);
    } catch (err) {
      setError("Failed to load analytics: " + err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAnalytics();
  }, []);

  const handleGenerateReport = async () => {
    setGeneratingReport(true);
    setError(null);

    try {
      const response = await generateAnalyticsReport(startDate, endDate, 'pdf');
      
      // Convert hex string back to bytes and download
      const binaryString = atob(response.data);
      const bytes = new Uint8Array(binaryString.length);
      for (let i = 0; i < binaryString.length; i++) {
        bytes[i] = binaryString.charCodeAt(i);
      }
      
      const blob = new Blob([bytes], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `analytics-report-${new Date().toISOString().split('T')[0]}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      setError("Failed to generate report: " + err.message);
    } finally {
      setGeneratingReport(false);
    }
  };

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
      <div className="container" style={{ marginTop: 40 }}>
        <div className="header">
          <div className="brand">
            <div className="logo">📊</div>
            <div>
              <div className="title">Analytics & Reporting</div>
              <div className="subtitle">View fraud trends and statistics</div>
            </div>
          </div>
          <Link href="/dashboard" className="button secondary">← Back</Link>
        </div>

        {error && <Alert type="error">{error}</Alert>}

        {/* Date Range and Filters */}
        <Card style={{ marginTop: 24, marginBottom: 24 }}>
          <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8' }}>Filters</h3>
          
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 16, marginBottom: 16 }}>
            <div>
              <label style={{ display: 'block', marginBottom: 8, fontSize: 13, color: 'var(--muted)', fontWeight: 500 }}>
                Start Date
              </label>
              <input
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                style={{
                  width: '100%',
                  padding: '8px 12px',
                  borderRadius: 6,
                  border: '1px solid var(--border)',
                  backgroundColor: 'rgba(26, 26, 46, 0.5)',
                  color: '#e8e8f0',
                  fontSize: 14,
                }}
              />
            </div>

            <div>
              <label style={{ display: 'block', marginBottom: 8, fontSize: 13, color: 'var(--muted)', fontWeight: 500 }}>
                End Date
              </label>
              <input
                type="date"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
                style={{
                  width: '100%',
                  padding: '8px 12px',
                  borderRadius: 6,
                  border: '1px solid var(--border)',
                  backgroundColor: 'rgba(26, 26, 46, 0.5)',
                  color: '#e8e8f0',
                  fontSize: 14,
                }}
              />
            </div>

            <div>
              <label style={{ display: 'block', marginBottom: 8, fontSize: 13, color: 'var(--muted)', fontWeight: 500 }}>
                Granularity
              </label>
              <select
                value={granularity}
                onChange={(e) => setGranularity(e.target.value)}
                style={{
                  width: '100%',
                  padding: '8px 12px',
                  borderRadius: 6,
                  border: '1px solid var(--border)',
                  backgroundColor: 'rgba(26, 26, 46, 0.5)',
                  color: '#e8e8f0',
                  fontSize: 14,
                }}
              >
                <option value="daily">Daily</option>
                <option value="weekly">Weekly</option>
                <option value="monthly">Monthly</option>
              </select>
            </div>
          </div>

          <div style={{ display: 'flex', gap: 8 }}>
            <Button onClick={loadAnalytics} disabled={loading}>
              {loading ? '🔄 Loading...' : '🔍 Load Analytics'}
            </Button>
            <Button variant="secondary" onClick={handleGenerateReport} disabled={generatingReport || !trends}>
              {generatingReport ? '📄 Generating...' : '📄 Generate PDF Report'}
            </Button>
          </div>
        </Card>

        {/* Summary Statistics */}
        {trends && (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: 12, marginBottom: 24 }}>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Total Analyses</p>
              <p style={{ margin: '8px 0 0 0', fontSize: 24, fontWeight: 700, color: 'var(--accent-blue)' }}>
                {trends.total_analyses}
              </p>
            </Card>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>High Risk</p>
              <p style={{ margin: '8px 0 0 0', fontSize: 24, fontWeight: 700, color: 'var(--error)' }}>
                {trends.high_risk_count}
              </p>
            </Card>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Suspicious</p>
              <p style={{ margin: '8px 0 0 0', fontSize: 24, fontWeight: 700, color: 'var(--warning)' }}>
                {trends.suspicious_count}
              </p>
            </Card>
            <Card>
              <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Safe</p>
              <p style={{ margin: '8px 0 0 0', fontSize: 24, fontWeight: 700, color: 'var(--success)' }}>
                {trends.safe_count}
              </p>
            </Card>
          </div>
        )}

        {/* Trends Chart */}
        {trends && trends.fraud_trends && trends.fraud_trends.length > 0 && (
          <Card style={{ marginBottom: 24 }}>
            <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8' }}>📈 Fraud Trends</h3>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                <thead>
                  <tr style={{ borderBottom: '1px solid var(--border)' }}>
                    <th style={{ textAlign: 'left', padding: '12px', color: 'var(--muted)', fontWeight: 500, fontSize: 12 }}>Date</th>
                    <th style={{ textAlign: 'right', padding: '12px', color: 'var(--muted)', fontWeight: 500, fontSize: 12 }}>Total</th>
                    <th style={{ textAlign: 'right', padding: '12px', color: 'var(--muted)', fontWeight: 500, fontSize: 12 }}>High Risk</th>
                    <th style={{ textAlign: 'right', padding: '12px', color: 'var(--muted)', fontWeight: 500, fontSize: 12 }}>Suspicious</th>
                    <th style={{ textAlign: 'right', padding: '12px', color: 'var(--muted)', fontWeight: 500, fontSize: 12 }}>Safe</th>
                  </tr>
                </thead>
                <tbody>
                  {trends.fraud_trends.map((trend, idx) => (
                    <tr key={idx} style={{ borderBottom: '1px solid var(--border)' }}>
                      <td style={{ padding: '12px', color: '#e8e8f0', fontSize: 13 }}>{trend.date}</td>
                      <td style={{ textAlign: 'right', padding: '12px', color: '#e8e8f0', fontSize: 13 }}>{trend.total_analyses}</td>
                      <td style={{ textAlign: 'right', padding: '12px', color: 'var(--error)', fontSize: 13, fontWeight: 600 }}>{trend.high_risk_count}</td>
                      <td style={{ textAlign: 'right', padding: '12px', color: 'var(--warning)', fontSize: 13, fontWeight: 600 }}>{trend.suspicious_count}</td>
                      <td style={{ textAlign: 'right', padding: '12px', color: 'var(--success)', fontSize: 13, fontWeight: 600 }}>{trend.safe_count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}

        {/* Threat Analysis */}
        {threats && threats.threats && threats.threats.length > 0 && (
          <Card>
            <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8' }}>⚠️ Threat Categories</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: 12 }}>
              {threats.threats.map((threat, idx) => (
                <div
                  key={idx}
                  style={{
                    padding: 12,
                    borderRadius: 8,
                    backgroundColor: 'rgba(255, 165, 2, 0.1)',
                    border: '1px solid rgba(255, 165, 2, 0.3)',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                    <p style={{ margin: 0, fontWeight: 600, color: '#e8e8f0' }}>{threat.category}</p>
                    <Badge level="Suspicious">{threat.count}</Badge>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12, color: 'var(--muted)' }}>
                    <span>{threat.percentage.toFixed(1)}% of total</span>
                    <span>Trend: {threat.trend}</span>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        )}

        {loading && (
          <Card style={{ textAlign: 'center', padding: 40 }}>
            <p style={{ color: 'var(--muted)' }}>Loading analytics data...</p>
          </Card>
        )}

        {!loading && !trends && !error && (
          <Card style={{ textAlign: 'center', padding: 40 }}>
            <p style={{ color: 'var(--muted)' }}>Click "Load Analytics" to view your fraud trends</p>
          </Card>
        )}
      </div>
    </div>
  );
}
