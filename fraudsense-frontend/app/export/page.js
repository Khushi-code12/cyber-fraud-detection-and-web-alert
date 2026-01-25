"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import Button from "@/components/Button";
import Card from "@/components/Card";
import Alert from "@/components/Alert";
import Badge from "@/components/Badge";
import { exportAnalyses, getExportSummary } from "@/utils/api";

export default function ExportPage() {
  const [startDate, setStartDate] = useState(() => {
    const date = new Date();
    date.setDate(date.getDate() - 30);
    return date.toISOString().split('T')[0];
  });
  const [endDate, setEndDate] = useState(new Date().toISOString().split('T')[0]);
  const [riskLevels, setRiskLevels] = useState(['Safe', 'Suspicious', 'High Risk']);
  const [format, setFormat] = useState('csv');
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState(null);

  const loadSummary = async () => {
    setLoading(true);
    setError(null);

    try {
      const data = await getExportSummary(startDate, endDate, riskLevels);
      setSummary(data.data);
    } catch (err) {
      setError("Failed to load export summary: " + err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSummary();
  }, []);

  const handleToggleRiskLevel = (level) => {
    setRiskLevels(prev =>
      prev.includes(level)
        ? prev.filter(l => l !== level)
        : [...prev, level]
    );
  };

  const handleExport = async () => {
    setExporting(true);
    setError(null);
    setMessage(null);

    try {
      const response = await exportAnalyses(startDate, endDate, riskLevels, format);
      
      if (format === 'csv') {
        // Handle CSV download
        const blob = new Blob([response], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `fraudsense-analyses-${new Date().toISOString().split('T')[0]}.csv`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      } else {
        // Handle PDF download
        const binaryString = atob(response.data);
        const bytes = new Uint8Array(binaryString.length);
        for (let i = 0; i < binaryString.length; i++) {
          bytes[i] = binaryString.charCodeAt(i);
        }
        
        const blob = new Blob([bytes], { type: 'application/pdf' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `fraudsense-analyses-${new Date().toISOString().split('T')[0]}.pdf`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      }

      setMessage({ type: 'success', text: `Export completed! File downloaded as ${format.toUpperCase()}.` });
    } catch (err) {
      setError("Failed to export data: " + err.message);
    } finally {
      setExporting(false);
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
      <div className="container" style={{ maxWidth: 700, marginTop: 40 }}>
        <div className="header">
          <div className="brand">
            <div className="logo">📥</div>
            <div>
              <div className="title">Export Data</div>
              <div className="subtitle">Download your analysis history</div>
            </div>
          </div>
          <Link href="/dashboard" className="button secondary">← Back</Link>
        </div>

        {error && <Alert type="error">{error}</Alert>}
        {message && <Alert type={message.type}>{message.text}</Alert>}

        {/* Export Options */}
        <Card style={{ marginTop: 24, marginBottom: 24 }}>
          <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8' }}>Export Options</h3>

          {/* Date Range */}
          <div style={{ marginBottom: 20 }}>
            <label style={{ display: 'block', marginBottom: 8, fontSize: 13, color: 'var(--muted)', fontWeight: 500 }}>
              Date Range
            </label>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
              <div>
                <label style={{ display: 'block', marginBottom: 4, fontSize: 12, color: 'var(--muted)' }}>Start Date</label>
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
                <label style={{ display: 'block', marginBottom: 4, fontSize: 12, color: 'var(--muted)' }}>End Date</label>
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
            </div>
          </div>

          {/* Risk Levels */}
          <div style={{ marginBottom: 20 }}>
            <label style={{ display: 'block', marginBottom: 8, fontSize: 13, color: 'var(--muted)', fontWeight: 500 }}>
              Risk Levels to Include
            </label>
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
              {['Safe', 'Suspicious', 'High Risk'].map(level => (
                <button
                  key={level}
                  onClick={() => handleToggleRiskLevel(level)}
                  style={{
                    padding: '8px 12px',
                    borderRadius: 6,
                    border: riskLevels.includes(level) ? '2px solid var(--accent-blue)' : '1px solid var(--border)',
                    backgroundColor: riskLevels.includes(level) ? 'rgba(59, 130, 246, 0.2)' : 'rgba(26, 26, 46, 0.5)',
                    color: '#e8e8f0',
                    cursor: 'pointer',
                    fontSize: 13,
                    fontWeight: 500,
                    transition: 'all 0.2s ease',
                  }}
                >
                  {riskLevels.includes(level) ? '✓ ' : ''}{level}
                </button>
              ))}
            </div>
          </div>

          {/* Format Selection */}
          <div style={{ marginBottom: 20 }}>
            <label style={{ display: 'block', marginBottom: 8, fontSize: 13, color: 'var(--muted)', fontWeight: 500 }}>
              Export Format
            </label>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
              <button
                onClick={() => setFormat('csv')}
                style={{
                  padding: '12px',
                  borderRadius: 6,
                  border: format === 'csv' ? '2px solid var(--accent-blue)' : '1px solid var(--border)',
                  backgroundColor: format === 'csv' ? 'rgba(59, 130, 246, 0.2)' : 'rgba(26, 26, 46, 0.5)',
                  color: '#e8e8f0',
                  cursor: 'pointer',
                  fontSize: 13,
                  fontWeight: 500,
                  transition: 'all 0.2s ease',
                }}
              >
                {format === 'csv' ? '✓ ' : ''}CSV (Spreadsheet)
              </button>
              <button
                onClick={() => setFormat('pdf')}
                style={{
                  padding: '12px',
                  borderRadius: 6,
                  border: format === 'pdf' ? '2px solid var(--accent-blue)' : '1px solid var(--border)',
                  backgroundColor: format === 'pdf' ? 'rgba(59, 130, 246, 0.2)' : 'rgba(26, 26, 46, 0.5)',
                  color: '#e8e8f0',
                  cursor: 'pointer',
                  fontSize: 13,
                  fontWeight: 500,
                  transition: 'all 0.2s ease',
                }}
              >
                {format === 'pdf' ? '✓ ' : ''}PDF (Report)
              </button>
            </div>
          </div>

          {/* Action Buttons */}
          <div style={{ display: 'flex', gap: 8 }}>
            <Button onClick={loadSummary} disabled={loading} variant="secondary">
              {loading ? '🔄 Loading...' : '🔍 Update Summary'}
            </Button>
            <Button onClick={handleExport} disabled={exporting || !summary}>
              {exporting ? '📥 Exporting...' : `📥 Export as ${format.toUpperCase()}`}
            </Button>
          </div>
        </Card>

        {/* Export Summary */}
        {summary && (
          <Card style={{ marginBottom: 24 }}>
            <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8' }}>📊 Export Summary</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(120px, 1fr))', gap: 12 }}>
              <div style={{ padding: 12, borderRadius: 6, backgroundColor: 'rgba(59, 130, 246, 0.1)', border: '1px solid rgba(59, 130, 246, 0.3)' }}>
                <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Total Records</p>
                <p style={{ margin: '8px 0 0 0', fontSize: 20, fontWeight: 700, color: 'var(--accent-blue)' }}>
                  {summary.total_count || 0}
                </p>
              </div>
              <div style={{ padding: 12, borderRadius: 6, backgroundColor: 'rgba(255, 23, 68, 0.1)', border: '1px solid rgba(255, 23, 68, 0.3)' }}>
                <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>High Risk</p>
                <p style={{ margin: '8px 0 0 0', fontSize: 20, fontWeight: 700, color: 'var(--error)' }}>
                  {summary.high_risk_count || 0}
                </p>
              </div>
              <div style={{ padding: 12, borderRadius: 6, backgroundColor: 'rgba(255, 165, 2, 0.1)', border: '1px solid rgba(255, 165, 2, 0.3)' }}>
                <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Suspicious</p>
                <p style={{ margin: '8px 0 0 0', fontSize: 20, fontWeight: 700, color: 'var(--warning)' }}>
                  {summary.suspicious_count || 0}
                </p>
              </div>
              <div style={{ padding: 12, borderRadius: 6, backgroundColor: 'rgba(0, 208, 132, 0.1)', border: '1px solid rgba(0, 208, 132, 0.3)' }}>
                <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Safe</p>
                <p style={{ margin: '8px 0 0 0', fontSize: 20, fontWeight: 700, color: 'var(--success)' }}>
                  {summary.safe_count || 0}
                </p>
              </div>
            </div>
          </Card>
        )}

        {/* Format Information */}
        <Card style={{ backgroundColor: 'rgba(59, 130, 246, 0.1)', border: '1px solid rgba(59, 130, 246, 0.3)' }}>
          <h4 style={{ margin: '0 0 12px 0', color: '#3b82f6' }}>ℹ️ Export Formats</h4>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: 12 }}>
            <div>
              <p style={{ margin: '0 0 8px 0', fontWeight: 600, color: '#e8e8f0' }}>📊 CSV Format</p>
              <ul style={{ margin: 0, paddingLeft: 20, color: 'var(--muted)', fontSize: 12 }}>
                <li>Open in Excel or Google Sheets</li>
                <li>Includes all analysis details</li>
                <li>Easy to filter and sort</li>
              </ul>
            </div>
            <div>
              <p style={{ margin: '0 0 8px 0', fontWeight: 600, color: '#e8e8f0' }}>📄 PDF Format</p>
              <ul style={{ margin: 0, paddingLeft: 20, color: 'var(--muted)', fontSize: 12 }}>
                <li>Professional report format</li>
                <li>Includes summary statistics</li>
                <li>Ready to share or print</li>
              </ul>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}
