"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import Button from "@/components/Button";
import Badge from "@/components/Badge";
import Card from "@/components/Card";
import Alert from "@/components/Alert";
import SafetyAssistant from "@/components/SafetyAssistant";
import TrustVerifier from "@/components/TrustVerifier";
import { analyze, emergencyLockdown } from "@/utils/api";
import { validateMessage } from "@/utils/validation";

export default function Dashboard() {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [analysisHistory, setAnalysisHistory] = useState([]);
  const [elderMode, setElderMode] = useState(false);

  // Load analysis history from localStorage on component mount
  useEffect(() => {
    const savedHistory = localStorage.getItem('fraudsense-analysis-history');
    if (savedHistory) {
      try {
        const parsedHistory = JSON.parse(savedHistory);
        setAnalysisHistory(parsedHistory);
      } catch (error) {
        console.error('Error loading analysis history:', error);
      }
    }
  }, []);

  // Save analysis history to localStorage whenever it changes
  useEffect(() => {
    if (analysisHistory.length > 0) {
      localStorage.setItem('fraudsense-analysis-history', JSON.stringify(analysisHistory.slice(0, 50))); // Keep last 50 analyses
    }
  }, [analysisHistory]);
  const [communityReports, setCommunityReports] = useState({});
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

      // Check for duplicates (mock implementation)
      const isDuplicate = analysisHistory.some(item => item.text === newAnalysis.text);
      if (isDuplicate) {
        setDuplicates([...duplicates, { text: newAnalysis.text, occurrences: 2 }]);
      }
    } catch (err) {
      setError(err.message || "Failed to analyze message");
    } finally {
      setLoading(false);
    }
  };

  const filteredHistory = analysisHistory;

  return (
    <div
      style={{
        minHeight: "100vh",
        paddingBottom: 40,
        fontSize: elderMode ? "16px" : "14px",
        background: "url('https://png.pngtree.com/background/20231016/original/pngtree-digital-intrusion-3d-render-of-criminal-cybercrime-picture-image_5580893.jpg') center/cover no-repeat",
        backgroundColor: "#1a1a2e",
        position: "relative",
        overflow: "hidden",
      }}
    >
      {/* Animated Background Elements */}
      <style>{`
        @keyframes float {
          0%, 100% { transform: translateY(0px) rotate(0deg); opacity: 0.1; }
          50% { transform: translateY(-20px) rotate(10deg); opacity: 0.15; }
        }
        @keyframes pulse-glow {
          0%, 100% { box-shadow: 0 0 20px rgba(59, 130, 246, 0.3); }
          50% { box-shadow: 0 0 30px rgba(59, 130, 246, 0.6); }
        }
        @keyframes pulse-emergency {
          0%, 100% { 
            transform: translateX(-50%) scale(1);
            box-shadow: 0 0 20px rgba(255, 23, 68, 0.5), 0 0 40px rgba(255, 23, 68, 0.3);
          }
          50% { 
            transform: translateX(-50%) scale(1.05);
            box-shadow: 0 0 30px rgba(255, 23, 68, 0.8), 0 0 60px rgba(255, 23, 68, 0.5);
          }
        }
          0%, 100% { box-shadow: 0 0 20px rgba(0, 212, 255, 0.3); }
          50% { box-shadow: 0 0 40px rgba(0, 212, 255, 0.5); }
        }
        @keyframes drift {
          0% { transform: translateX(0) translateY(0); }
          50% { transform: translateX(20px) translateY(-20px); }
          100% { transform: translateX(0) translateY(0); }
        }
        .bg-orb {
          position: absolute;
          border-radius: 50%;
          filter: blur(40px);
          opacity: 0.1;
          mix-blend-mode: screen;
        }
        .bg-orb-1 {
          width: 200px;
          height: 200px;
          background: #00d4ff;
          top: 10%;
          left: 10%;
          animation: float 8s ease-in-out infinite;
        }
        .bg-orb-2 {
          width: 150px;
          height: 150px;
          background: #ff00ff;
          top: 60%;
          right: 10%;
          animation: float 10s ease-in-out infinite 2s;
        }
        .bg-orb-3 {
          width: 180px;
          height: 180px;
          background: #00ff88;
          bottom: 20%;
          left: 50%;
          animation: float 12s ease-in-out infinite 1s;
        }
        .grid-bg {
          position: absolute;
          width: 100%;
          height: 100%;
          background-image: 
            linear-gradient(rgba(0, 212, 255, 0.05) 1px, transparent 1px),
            linear-gradient(90deg, rgba(0, 212, 255, 0.05) 1px, transparent 1px);
          background-size: 50px 50px;
          top: 0;
          left: 0;
        }
      `}</style>

      {/* Animated Background Orbs */}
      <div className="bg-orb bg-orb-1"></div>
      <div className="bg-orb bg-orb-2"></div>
      <div className="bg-orb bg-orb-3"></div>
      <div className="grid-bg"></div>

      {/* Content with relative positioning */}
      <div style={{ position: "relative", zIndex: 1 }}>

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
            <Link href="/notifications" className="button secondary">🔔 Notifications</Link>
            <Link href="/analytics" className="button secondary">📊 Analytics</Link>
            <Link href="/news" className="button secondary">📰 News</Link>
            <Link href="/export" className="button secondary">📥 Export Data</Link>
            <Link href="/fraud-risk-manager" className="button secondary">Risk Manager</Link>
            <Link href="/message-analysis" className="button secondary">Message Analysis</Link>
            <Link href="/monitoring" className="button secondary">📊 Monitoring</Link>
            <Link href="/admin" className="button secondary">⚙️ Admin</Link>
            <Link href="/" className="button secondary">Home</Link>
          </div>
        </div>
      </div>

      {/* Trust Verifier - Phone/Email/Link Checker */}
      <div className="container" style={{ marginBottom: 24 }}>
        <TrustVerifier elderMode={elderMode} />
      </div>

      {/* Public Alerts Section */}
      <div className="container" style={{ marginBottom: 24 }}>
        <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8', fontSize: elderMode ? "24px" : "18px" }}>⚠️ Public Alerts - Suspicious Content</h3>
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
        <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8', fontSize: elderMode ? "24px" : "18px" }}>📊 Admin Analytics</h3>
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

      {/* Message Analysis - Animated Form */}
      <div className="container" style={{ marginBottom: 24, animation: 'slideIn 0.3s ease' }}>
        <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8', fontSize: elderMode ? "24px" : "18px" }}>🔍 Message Analysis</h3>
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

      {/* Status Tracking & Duplicate Detection */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: 24 }}>
        {/* Analysis History - Status Tracking */}
        <div className="container">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
            <h3 style={{ margin: 0, color: '#f0f0f8', fontSize: elderMode ? "24px" : "18px" }}>
              📈 Analysis History ({analysisHistory.length})
            </h3>
            {analysisHistory.length > 0 && (
              <Button
                onClick={() => {
                  if (confirm("Clear all analysis history?")) {
                    setAnalysisHistory([]);
                    localStorage.removeItem('fraudsense-analysis-history');
                  }
                }}
                style={{
                  fontSize: elderMode ? "14px" : "12px",
                  padding: "6px 12px",
                  background: "rgba(255, 51, 51, 0.2)",
                  border: "1px solid rgba(255, 51, 51, 0.5)",
                  color: "var(--error)"
                }}
              >
                🗑️ Clear History
              </Button>
            )}
          </div>
          <div style={{ maxHeight: 400, overflowY: 'auto' }}>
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

        {/* Duplicate Detection */}
        <div className="container">
          <h3 style={{ margin: '0 0 16px 0', color: '#f0f0f8', fontSize: elderMode ? "24px" : "18px" }}>🔄 Duplicate Detection</h3>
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
      </div>

      {/* Safety Assistant Chatbot */}
      <SafetyAssistant elderMode={elderMode} />
      
      {/* Footer with Emergency Lockdown Button */}
      <div
        style={{
          marginTop: 40,
          paddingTop: 24,
          borderTop: "3px solid #ff5722",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: 16,
        }}
        className="container"
      >
        <div style={{ fontSize: 14, color: "var(--muted)" }}>
          <p style={{ margin: 0, fontWeight: 600, color: "#f0f0f8" }}>Fraudsense AI</p>
          <p style={{ margin: "4px 0 0 0", fontSize: 12 }}>© 2025 Fraud Detection System. Stay Safe Online.</p>
        </div>
        
        <Button
          onClick={async () => {
            if (confirm("🚨 EMERGENCY LOCKDOWN 🚨\n\nThis will:\n• Block all suspicious contacts\n• Alert your trusted contacts\n• Secure your accounts\n\nAre you being scammed RIGHT NOW?")) {
              setError(null);
              setLoading(true);
              
              try {
                // Call emergency lockdown API
                const lockdownResponse = await emergencyLockdown();
                
                setResult({
                  id: lockdownResponse.lockdown_id,
                  score: 100,
                  risk_level: "EMERGENCY LOCKDOWN ACTIVATED",
                  reasons: [
                    "🚨 Emergency mode activated",
                    "🔒 All accounts secured",
                    "📞 Trusted contacts notified",
                    "🛡️ Maximum protection enabled",
                    `Lockdown ID: ${lockdownResponse.lockdown_id}`
                  ]
                });
                
                // Add emergency entry to history
                const emergencyAnalysis = {
                  id: analysisHistory.length + 1,
                  text: "🚨 EMERGENCY LOCKDOWN ACTIVATED",
                  risk: "EMERGENCY",
                  score: 100,
                  timestamp: new Date().toLocaleTimeString(),
                  status: "Emergency",
                };
                setAnalysisHistory([emergencyAnalysis, ...analysisHistory.slice(0, 9)]);
                
              } catch (err) {
                setError("Failed to activate emergency lockdown: " + err.message);
              } finally {
                setLoading(false);
              }
            }
          }}
          disabled={loading}
          style={{
            background: loading ? "rgba(255, 23, 68, 0.5)" : "linear-gradient(135deg, #ff1744, #d50000)",
            color: "white",
            fontSize: "14px",
            fontWeight: "bold",
            padding: "10px 16px",
            borderRadius: 8,
            border: "2px solid #ff5722",
            boxShadow: loading ? "none" : "0 0 15px rgba(255, 23, 68, 0.4)",
            animation: loading ? "none" : "pulse-emergency 2s infinite",
            cursor: loading ? "not-allowed" : "pointer",
            textTransform: "uppercase",
            letterSpacing: "0.5px",
            whiteSpace: "nowrap",
          }}
        >
          {loading ? "🔒 ACTIVATING..." : "🚨 I'M BEING SCAMMED RIGHT NOW! 🚨"}
        </Button>
      </div>
      </div>
    </div>
  );
}
