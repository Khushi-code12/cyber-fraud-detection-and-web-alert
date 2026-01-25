"use client";

import Link from "next/link";
import CyberNews from "@/components/CyberNews";

export default function NewsPage() {
  return (
    <div style={{ minHeight: "100vh", paddingBottom: 40, background: "linear-gradient(135deg, rgba(26, 26, 46, 0.95), rgba(26, 26, 46, 0.95)), url('https://wallpaperaccess.com/full/6940687.jpg') center/cover no-repeat fixed", backgroundColor: "#1a1a2e" }}>
      {/* Header */}
      <div className="container" style={{ marginBottom: 24 }}>
        <div className="header">
          <div className="brand">
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <div className="logo">FS</div>
              <div>
                <div className="title">Fraudsense AI</div>
                <div className="subtitle">Stay updated with latest cyber security threats</div>
              </div>
            </div>
          </div>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            <Link href="/profile" className="button secondary">👤 Profile</Link>
            <Link href="/dashboard" className="button secondary">Dashboard</Link>
            <Link href="/fraud-risk-manager" className="button secondary">Risk Manager</Link>
            <Link href="/" className="button secondary">Home</Link>
          </div>
        </div>
      </div>

      {/* News Section */}
      <div className="container">
        <CyberNews />
      </div>
    </div>
  );
}
