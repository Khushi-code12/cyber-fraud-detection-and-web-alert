"use client";

import Link from "next/link";
import ProfileSection from "@/components/ProfileSection";

export default function ProfilePage() {
  return (
    <div
      style={{
        minHeight: "100vh",
        paddingBottom: 40,
        fontSize: "14px",
        background: "url('https://static.vecteezy.com/system/resources/thumbnails/000/680/503/small_2x/secure-digital-security-system-concept.jpg') center/cover no-repeat",
        backgroundColor: "#1a1a2e",
        position: "relative",
        overflow: "hidden",
      }}
    >
      {/* Header */}
      <div className="container" style={{ marginBottom: 24 }}>
        <div className="header">
          <div className="brand">
            <div className="logo" style={{ fontSize: "24px" }}>FS</div>
            <div>
              <div className="title" style={{ fontSize: "24px" }}>User Profile</div>
              <div className="subtitle" style={{ fontSize: "14px" }}>Manage your account information</div>
            </div>
          </div>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            <Link href="/dashboard" className="button secondary">Dashboard</Link>
            <Link href="/fraud-risk-manager" className="button secondary">Risk Manager</Link>
            <Link href="/message-analysis" className="button secondary">Message Analysis</Link>
            <Link href="/" className="button secondary">Home</Link>
          </div>
        </div>
      </div>

      {/* Profile Section */}
      <div className="container" style={{ marginBottom: 24 }}>
        <ProfileSection elderMode={false} />
      </div>
    </div>
  );
}
