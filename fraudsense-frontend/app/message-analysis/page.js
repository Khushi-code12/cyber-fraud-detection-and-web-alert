"use client";

import { useState } from "react";
import Link from "next/link";
import Button from "@/components/Button";
import Badge from "@/components/Badge";
import Card from "@/components/Card";
import Alert from "@/components/Alert";
import SafetyAssistant from "@/components/SafetyAssistant";
import TrustVerifier from "@/components/TrustVerifier";
import { analyze } from "@/utils/api";
import { validateMessage } from "@/utils/validation";

export default function MessageAnalysis() {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [analysisHistory, setAnalysisHistory] = useState([]);
  const [elderMode, setElderMode] = useState(false);

  const sampleMessages = [
    "You have won a prize! Click http://malicious to claim now!",
    "Your OTP is 123456. Do not share it with anyone.",
    "Act now to claim your reward before it expires!",
  ];

  const analyzeMessage = async () => {
    setError(null);
    setResult(null);

    if (!validateMessage(text)) {
      setError("Message must be 3-1000 characters");
      return;
    }

    setLoading(true);
    try {
      const data = await analyze(text);
      setResult(data);
      
      // Add to history
      const newAnalysis = {
        id: analysisHistory.length + 1,
        text: text.substring(0, 50) + (text.length > 50 ? "..." : ""),
        risk: data.risk_level,
        score: data.score,
        timestamp: new Date().toLocaleTimeString(),
        status: data.risk_level === "Safe" ? "Safe" : "Flagged",
      };
      setAnalysisHistory([newAnalysis, ...analysisHistory.slice(0, 9)]);
    } catch (err) {
      setError(err.message || "Failed to analyze message");
    } finally {
      setLoading(false);
    }
  };

  const filteredHistory = analysisHistory;

  return (
    <div style={{ minHeight: "100vh", paddingBottom: 40, fontSize: elderMode ? "16px" : "14px", background: "linear-gradient(135deg, #0f1419 0%, #1a2332 50%, #0d1b2a 100%)", backgroundColor: "#0f1419" }}>
      {/* Elder Mode Toggle */}
      <div
        style={{
          position: "fixed",
          top: 16,
          right: 16,
          zIndex: 999,
          display: "flex",
          gap: 8,
          alignItems: "center",
          background: "rgba(26, 26, 46, 0.8)",
          padding: "12px 16px",
          borderRadius: 8,
          border: "1px solid var(--border)",
          backdropFilter: "blur(10px)",
        }}
      >
        <label
          style={{
            display: "flex",
            alignItems: "center",
            gap: 8,
            cursor: "pointer",
            color: "#e8e8f0",
            fontWeight: 500,
            fontSize: elderMode ? "15px" : "13px",
          }}
        >
          <input
            type="checkbox"
            checked={elderMode}
            onChange={() => setElderMode(!elderMode)}
            style={{ cursor: "pointer", width: 18, height: 18 }}
          />
          👴 Senior Citizen Mode
        </label>
      </div>

      {/* Header */}
      <div className="container" style={{ marginBottom: 24, marginTop: elderMode ? 60 : 0 }}>
        <div className="header">
          <div className="brand">
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <div className="logo" style={{ fontSize: elderMode ? "32px" : "24px" }}>FS</div>
              <div>
                <div className="title" style={{ fontSize: elderMode ? "28px" : "24px", margin: 0 }}>Fraudsense AI</div>
                <div className="subtitle" style={{ fontSize: elderMode ? "16px" : "14px" }}>Paste an SMS or message to check risk</div>
              </div>
            </div>
          </div>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            <Link href="/profile" className="button secondary">👤 Profile</Link>
            <Link href="/dashboard" className="button secondary">Dashboard</Link>
            <Link href="/fraud-risk-manager" className="button secondary">Risk Manager</Link>
            <Link href="/news" className="button secondary">📰 News</Link>
            <Link href="/" className="button secondary">Home</Link>
          </div>
        </div>
      </div>

      {/* Message Analysis - Animated Form */}
      <div className="container" style={{ marginBottom: 24, animation: 'slideIn 0.3s ease' }}>
        <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8' }}>🔍 Message Analysis</h3>
        <label style={{ display: 'block', marginBottom: 8, fontSize: 13, color: 'var(--muted)', fontWeight: 500 }}>
          Message Text <span style={{ color: 'var(--orange)' }}>*</span>
        </label>
        <textarea
          className="input"
          placeholder="Paste SMS, message, or suspicious text here..."
          value={text}
          onChange={(e) => setText(e.target.value)}
          maxLength={1000}
          disabled={loading}
          style={{ animation: 'slideIn 0.3s ease' }}
        />
        <div style={{ marginTop: 6, fontSize: 12, color: 'var(--muted)' }}>
          {text.length}/1000
        </div>

        <div style={{ height: 12 }} />

        <div style={{ display: 'flex', gap: 10 }}>
          <Button onClick={analyzeMessage} disabled={loading}>
            {loading ? '🔄 Analyzing...' : '🔍 Check Risk'}
          </Button>
          <Button 
            variant="secondary"
            onClick={() => navigator.clipboard?.writeText(text || '')}
            disabled={!text}
          >
            📋 Copy
          </Button>
          <Button 
            variant="secondary"
            onClick={() => { setText(sampleMessages[Math.floor(Math.random() * sampleMessages.length)]); }}
          >
            Sample
          </Button>
          <Button 
            variant="secondary"
            onClick={() => { setText(''); setResult(null); setError(null); }}
          >
            Clear
          </Button>
        </div>

        {error && <Alert type="error">{error}</Alert>}

        {result && (
          <Card style={{ marginTop: 16, animation: 'slideIn 0.3s ease' }}>
            <div style={{ marginBottom: 12 }}>
              <p style={{ margin: '0 0 8px 0' }}>
                <b>Risk Score:</b> <span style={{ fontSize: 20, color: 'var(--orange-light)' }}>{result.score}</span>/100
              </p>
              <p style={{ margin: '8px 0' }}>
                <b>Risk Level:</b> <Badge level={result.risk_level} />
              </p>
              {result.id && <p style={{ margin: '8px 0', fontSize: 12, color: 'var(--muted)' }}><b>Analysis ID:</b> #{result.id}</p>}
            </div>
            
            {result.reasons && result.reasons.length > 0 && (
              <div>
                <p style={{ margin: '12px 0 8px 0' }}><b>Detected Indicators:</b></p>
                <ul style={{ margin: 0, paddingLeft: 20 }}>
                  {result.reasons.map((r, i) => (
                    <li key={i} style={{ marginBottom: 6, color: 'var(--muted)' }}>{r}</li>
                  ))}
                </ul>
              </div>
            )}

            {result.score === 0 && (
              <Alert type="success">This message appears to be safe.</Alert>
            )}
          </Card>
        )}
      </div>

      {/* Analysis History - Status Tracking */}
      <div className="container">
        <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8' }}>📈 Analysis History</h3>
        <div style={{ maxHeight: 500, overflowY: 'auto' }}>
          {filteredHistory.length > 0 ? (
            filteredHistory.map(item => (
              <div 
                key={item.id} 
                style={{
                  padding: 12,
                  marginBottom: 10,
                  borderRadius: 8,
                  background: 'rgba(26, 26, 46, 0.5)',
                  border: '1px solid var(--border)',
                  animation: 'slideIn 0.3s ease',
                  transition: 'all 0.2s ease',
                }}
                onMouseEnter={(e) => e.currentTarget.style.transform = 'translateX(4px)'}
                onMouseLeave={(e) => e.currentTarget.style.transform = 'translateX(0)'}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 }}>
                  <p style={{ margin: 0, fontSize: 12, color: '#e8e8f0' }}>{item.text}</p>
                  <Badge level={item.risk}>{item.risk}</Badge>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11, color: 'var(--muted)' }}>
                  <span>Score: {item.score}/100</span>
                  <span>⏰ {item.timestamp}</span>
                </div>
                <div style={{ marginTop: 6, padding: '6px 8px', borderRadius: 4, background: item.status === 'Flagged' ? 'rgba(255, 51, 51, 0.1)' : 'rgba(0, 208, 132, 0.1)', fontSize: 11, fontWeight: 700, color: item.status === 'Flagged' ? 'var(--error)' : 'var(--success)' }}>
                  Status: {item.status}
                </div>
              </div>
            ))
          ) : (
            <p style={{ color: 'var(--muted)', textAlign: 'center', padding: 20 }}>No analyses yet</p>
          )}
        </div>
      </div>

      {/* Safety Assistant Chatbot */}
      <SafetyAssistant elderMode={elderMode} />
    </div>
  );
}
