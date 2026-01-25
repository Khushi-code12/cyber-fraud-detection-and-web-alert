"use client";

import { useState } from "react";
import Link from "next/link";
import Button from "@/components/Button";
import Badge from "@/components/Badge";
import Card from "@/components/Card";
import CyberNews from "@/components/CyberNews";

export default function FraudRiskManager() {
  const [publicAlerts, setPublicAlerts] = useState([
    { id: 1, type: "URL", threat: "Phishing Link", count: 234, severity: "High Risk" },
    { id: 2, type: "OTP", threat: "OTP Theft", count: 156, severity: "High Risk" },
    { id: 3, type: "Message", threat: "Prize Scam", count: 189, severity: "Suspicious" },
    { id: 4, type: "Link", threat: "Malware Distribution", count: 412, severity: "High Risk" },
  ]);
  const [duplicates, setDuplicates] = useState([]);
  const [analytics, setAnalytics] = useState({
    totalScans: 1250,
    suspiciousDetected: 342,
    safeMessages: 908,
    avgRiskScore: 34,
    topThreats: ["Phishing", "Scam", "Malware"],
  });

  return (
    <div style={{ 
      minHeight: "100vh", 
      paddingBottom: 40, 
      background: "linear-gradient(135deg, rgba(26, 26, 46, 0.85), rgba(26, 26, 46, 0.85)), url('https://wallpaperaccess.com/full/6940687.jpg') center/cover no-repeat fixed",
      backgroundColor: "#1a1a2e"
    }}>
      {/* Header */}
      <div className="container" style={{ marginBottom: 24 }}>
        <div className="header">
          <div className="brand">
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <div className="logo">FS</div>
              <div>
                <div className="title">Fraudsense AI</div>
                <div className="subtitle">Monitor threats and manage fraud risks</div>
              </div>
            </div>
          </div>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            <Link href="/profile" className="button secondary">👤 Profile</Link>
            <Link href="/dashboard" className="button secondary">Dashboard</Link>
            <Link href="/message-analysis" className="button secondary">Message Analysis</Link>
            <Link href="/news" className="button secondary">📰 News</Link>
            <Link href="/" className="button secondary">Home</Link>
          </div>
        </div>
      </div>

      {/* Public Alerts Section */}
      <div className="container" style={{ marginBottom: 24 }}>
        <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8' }}>⚠️ Public Alerts - Suspicious Content</h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: 12 }}>
          {publicAlerts.map(alert => (
            <Card key={alert.id} style={{ animation: 'slideIn 0.3s ease' }}>
              <p style={{ margin: '0 0 8px 0', fontWeight: 700, color: 'var(--orange)' }}>
                {alert.type} - {alert.threat}
              </p>
              <p style={{ margin: '6px 0', fontSize: 14 }}>
                <span style={{ color: 'var(--muted)' }}>Reports:</span> <span style={{ fontWeight: 700, color: '#f0f0f8' }}>{alert.count}</span>
              </p>
              <Badge level={alert.severity}>{alert.severity}</Badge>
            </Card>
          ))}
        </div>
      </div>

      {/* Analytics Section */}
      <div className="container" style={{ marginBottom: 24 }}>
        <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8' }}>📊 Admin Analytics</h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: 12, marginBottom: 16 }}>
          <Card>
            <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Total Scans</p>
            <p style={{ margin: '8px 0 0 0', fontSize: 24, fontWeight: 700, color: 'var(--accent-blue)' }}>
              {analytics.totalScans.toLocaleString()}
            </p>
          </Card>
          <Card>
            <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Suspicious</p>
            <p style={{ margin: '8px 0 0 0', fontSize: 24, fontWeight: 700, color: 'var(--error)' }}>
              {analytics.suspiciousDetected}
            </p>
          </Card>
          <Card>
            <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Safe</p>
            <p style={{ margin: '8px 0 0 0', fontSize: 24, fontWeight: 700, color: 'var(--success)' }}>
              {analytics.safeMessages}
            </p>
          </Card>
          <Card>
            <p style={{ margin: 0, color: 'var(--muted)', fontSize: 12 }}>Avg Risk</p>
            <p style={{ margin: '8px 0 0 0', fontSize: 24, fontWeight: 700, color: 'var(--warning)' }}>
              {analytics.avgRiskScore}%
            </p>
          </Card>
        </div>
        <div>
          <p style={{ margin: '0 0 8px 0', fontSize: 13, fontWeight: 500, color: 'var(--muted)' }}>Top Threats:</p>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {analytics.topThreats.map((threat, i) => (
              <Badge key={i} level="High Risk">{threat}</Badge>
            ))}
          </div>
        </div>
      </div>

      {/* Duplicate Detection */}
      <div className="container" style={{ marginBottom: 24 }}>
        <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8' }}>🔄 Duplicate Detection</h3>
        <div style={{ maxHeight: 400, overflowY: 'auto' }}>
          {duplicates.length > 0 ? (
            duplicates.map((dup, i) => (
              <div 
                key={i} 
                style={{
                  padding: 12,
                  marginBottom: 10,
                  borderRadius: 8,
                  background: 'rgba(255, 165, 2, 0.1)',
                  border: '1px solid rgba(255, 165, 2, 0.3)',
                  animation: 'slideIn 0.3s ease',
                }}
              >
                <p style={{ margin: '0 0 6px 0', fontSize: 12, color: '#e8e8f0' }}>
                  🔁 {dup.text}
                </p>
                <Badge level="Suspicious">Duplicate ({dup.occurrences} times)</Badge>
              </div>
            ))
          ) : (
            <p style={{ color: 'var(--muted)', textAlign: 'center', padding: 20 }}>No duplicates detected</p>
          )}
        </div>
      </div>

      {/* Cyber News Section */}
      <div className="container" style={{ marginBottom: 24 }}>
        <CyberNews />
      </div>
    </div>
  );
}
