"use client";

import { useState } from "react";
import Button from "@/components/Button";
import Card from "@/components/Card";
import Alert from "@/components/Alert";
import Badge from "@/components/Badge";

export default function DataExport() {
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [riskLevels, setRiskLevels] = useState({
    Safe: true,
    Suspicious: true,
    "High Risk": true,
  });
  const [format, setFormat] = useState("csv");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [summary, setSummary] = useState(null);

  const handleRiskLevelChange = (level) => {
    setRiskLevels((prev) => ({
      ...prev,
      [level]: !prev[level],
    }));
  };

  const getSelectedRiskLevels = () => {
    return Object.keys(riskLevels).filter((level) => riskLevels[level]);
  };

  const fetchExportSummary = async () => {
    setError(null);
    setLoading(true);

    try {
      const token = localStorage.getItem("token");
      if (!token) {
        setError("Authentication required. Please log in.");
        setLoading(false);
        return;
      }

      const selectedLevels = getSelectedRiskLevels();
      const params = new URLSearchParams();

      if (startDate) params.append("start_date", startDate);
      if (endDate) params.append("end_date", endDate);
      if (selectedLevels.length > 0) {
        params.append("risk_levels", selectedLevels.join(","));
      }

      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/export/summary?${params}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!response.ok) {
        throw new Error("Failed to fetch export summary");
      }

      const data = await response.json();
      setSummary(data.data);
    } catch (err) {
      setError(err.message || "Failed to fetch export summary");
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async () => {
    setError(null);
    setSuccess(null);
    setLoading(true);

    try {
      const token = localStorage.getItem("token");
      if (!token) {
        setError("Authentication required. Please log in.");
        setLoading(false);
        return;
      }

      const selectedLevels = getSelectedRiskLevels();
      const params = new URLSearchParams();

      params.append("format", format);
      if (startDate) params.append("start_date", startDate);
      if (endDate) params.append("end_date", endDate);
      if (selectedLevels.length > 0) {
        params.append("risk_levels", selectedLevels.join(","));
      }

      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/export/analyses?${params}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!response.ok) {
        throw new Error("Failed to generate export");
      }

      // Get filename from Content-Disposition header
      const contentDisposition = response.headers.get("content-disposition");
      let filename = `fraudsense-export.${format}`;
      if (contentDisposition) {
        const filenameMatch = contentDisposition.match(/filename=([^;]+)/);
        if (filenameMatch) {
          filename = filenameMatch[1].replace(/"/g, "");
        }
      }

      // Download file
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);

      setSuccess(`Export downloaded successfully as ${filename}`);
    } catch (err) {
      setError(err.message || "Failed to export data");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card>
      <div style={{ marginBottom: 20 }}>
        <h3 style={{ margin: "0 0 16px 0", color: "#f0f0f8", fontSize: "18px" }}>
          📥 Export Your Data
        </h3>
        <p style={{ margin: "0 0 16px 0", color: "var(--muted)", fontSize: "14px" }}>
          Download your analysis history in CSV or PDF format with custom filters.
        </p>
      </div>

      {error && <Alert type="error">{error}</Alert>}
      {success && <Alert type="success">{success}</Alert>}

      {/* Date Range Selection */}
      <div style={{ marginBottom: 20 }}>
        <label style={{ display: "block", marginBottom: 8, fontSize: 13, color: "var(--muted)", fontWeight: 500 }}>
          Date Range (Optional)
        </label>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
          <div>
            <label style={{ display: "block", marginBottom: 4, fontSize: 12, color: "var(--muted)" }}>
              Start Date
            </label>
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              disabled={loading}
              style={{
                width: "100%",
                padding: "8px 12px",
                borderRadius: 6,
                border: "1px solid var(--border)",
                background: "rgba(26, 26, 46, 0.5)",
                color: "#e8e8f0",
                fontSize: 13,
                fontFamily: "inherit",
              }}
            />
          </div>
          <div>
            <label style={{ display: "block", marginBottom: 4, fontSize: 12, color: "var(--muted)" }}>
              End Date
            </label>
            <input
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              disabled={loading}
              style={{
                width: "100%",
                padding: "8px 12px",
                borderRadius: 6,
                border: "1px solid var(--border)",
                background: "rgba(26, 26, 46, 0.5)",
                color: "#e8e8f0",
                fontSize: 13,
                fontFamily: "inherit",
              }}
            />
          </div>
        </div>
      </div>

      {/* Risk Level Filter */}
      <div style={{ marginBottom: 20 }}>
        <label style={{ display: "block", marginBottom: 8, fontSize: 13, color: "var(--muted)", fontWeight: 500 }}>
          Risk Levels to Include
        </label>
        <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
          {Object.keys(riskLevels).map((level) => (
            <label
              key={level}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 8,
                cursor: "pointer",
                padding: "8px 12px",
                borderRadius: 6,
                background: riskLevels[level] ? "rgba(59, 130, 246, 0.2)" : "rgba(26, 26, 46, 0.5)",
                border: `1px solid ${riskLevels[level] ? "rgba(59, 130, 246, 0.5)" : "var(--border)"}`,
                transition: "all 0.2s ease",
              }}
            >
              <input
                type="checkbox"
                checked={riskLevels[level]}
                onChange={() => handleRiskLevelChange(level)}
                disabled={loading}
                style={{ cursor: "pointer", width: 16, height: 16 }}
              />
              <span style={{ fontSize: 13, color: "#e8e8f0" }}>
                <Badge level={level}>{level}</Badge>
              </span>
            </label>
          ))}
        </div>
      </div>

      {/* Format Selection */}
      <div style={{ marginBottom: 20 }}>
        <label style={{ display: "block", marginBottom: 8, fontSize: 13, color: "var(--muted)", fontWeight: 500 }}>
          Export Format
        </label>
        <div style={{ display: "flex", gap: 12 }}>
          <label
            style={{
              display: "flex",
              alignItems: "center",
              gap: 8,
              cursor: "pointer",
              padding: "8px 12px",
              borderRadius: 6,
              background: format === "csv" ? "rgba(59, 130, 246, 0.2)" : "rgba(26, 26, 46, 0.5)",
              border: `1px solid ${format === "csv" ? "rgba(59, 130, 246, 0.5)" : "var(--border)"}`,
              transition: "all 0.2s ease",
            }}
          >
            <input
              type="radio"
              name="format"
              value="csv"
              checked={format === "csv"}
              onChange={(e) => setFormat(e.target.value)}
              disabled={loading}
              style={{ cursor: "pointer", width: 16, height: 16 }}
            />
            <span style={{ fontSize: 13, color: "#e8e8f0" }}>📊 CSV (Spreadsheet)</span>
          </label>
          <label
            style={{
              display: "flex",
              alignItems: "center",
              gap: 8,
              cursor: "pointer",
              padding: "8px 12px",
              borderRadius: 6,
              background: format === "pdf" ? "rgba(59, 130, 246, 0.2)" : "rgba(26, 26, 46, 0.5)",
              border: `1px solid ${format === "pdf" ? "rgba(59, 130, 246, 0.5)" : "var(--border)"}`,
              transition: "all 0.2s ease",
            }}
          >
            <input
              type="radio"
              name="format"
              value="pdf"
              checked={format === "pdf"}
              onChange={(e) => setFormat(e.target.value)}
              disabled={loading}
              style={{ cursor: "pointer", width: 16, height: 16 }}
            />
            <span style={{ fontSize: 13, color: "#e8e8f0" }}>📄 PDF (Report)</span>
          </label>
        </div>
      </div>

      {/* Export Summary */}
      {summary && (
        <div style={{ marginBottom: 20, padding: 12, borderRadius: 6, background: "rgba(59, 130, 246, 0.1)", border: "1px solid rgba(59, 130, 246, 0.3)" }}>
          <p style={{ margin: "0 0 8px 0", fontSize: 12, fontWeight: 600, color: "#3b82f6" }}>
            📊 Export Preview
          </p>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(120px, 1fr))", gap: 8 }}>
            <div>
              <p style={{ margin: 0, fontSize: 11, color: "var(--muted)" }}>Total Analyses</p>
              <p style={{ margin: "4px 0 0 0", fontSize: 16, fontWeight: 700, color: "#e8e8f0" }}>
                {summary.total_count}
              </p>
            </div>
            <div>
              <p style={{ margin: 0, fontSize: 11, color: "var(--muted)" }}>High Risk</p>
              <p style={{ margin: "4px 0 0 0", fontSize: 16, fontWeight: 700, color: "#ff6b6b" }}>
                {summary.high_risk_count}
              </p>
            </div>
            <div>
              <p style={{ margin: 0, fontSize: 11, color: "var(--muted)" }}>Suspicious</p>
              <p style={{ margin: "4px 0 0 0", fontSize: 16, fontWeight: 700, color: "#ffa500" }}>
                {summary.suspicious_count}
              </p>
            </div>
            <div>
              <p style={{ margin: 0, fontSize: 11, color: "var(--muted)" }}>Safe</p>
              <p style={{ margin: "4px 0 0 0", fontSize: 16, fontWeight: 700, color: "#00d084" }}>
                {summary.safe_count}
              </p>
            </div>
            <div>
              <p style={{ margin: 0, fontSize: 11, color: "var(--muted)" }}>Avg Score</p>
              <p style={{ margin: "4px 0 0 0", fontSize: 16, fontWeight: 700, color: "#e8e8f0" }}>
                {summary.average_score.toFixed(1)}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Action Buttons */}
      <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
        <Button
          onClick={fetchExportSummary}
          disabled={loading}
          variant="secondary"
        >
          {loading ? "🔄 Loading..." : "👁️ Preview"}
        </Button>
        <Button
          onClick={handleExport}
          disabled={loading}
        >
          {loading ? "⏳ Exporting..." : `📥 Download ${format.toUpperCase()}`}
        </Button>
      </div>

      <p style={{ margin: "16px 0 0 0", fontSize: 12, color: "var(--muted)" }}>
        💡 Tip: Use filters to export specific data. CSV is best for spreadsheets, PDF for reports.
      </p>
    </Card>
  );
}
