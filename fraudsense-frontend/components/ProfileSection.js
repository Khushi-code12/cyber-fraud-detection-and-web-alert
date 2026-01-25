"use client";

import { useState, useEffect } from "react";
import Button from "./Button";
import Card from "./Card";

export default function ProfileSection({ elderMode = false }) {
  const [profile, setProfile] = useState({
    name: "",
    email: "",
    userId: "",
    city: "",
    state: "",
    phoneNumber: "",
  });

  const [editMode, setEditMode] = useState(false);
  const [tempProfile, setTempProfile] = useState({ ...profile });
  const [saveMessage, setSaveMessage] = useState("");

  // Load profile from localStorage on mount
  useEffect(() => {
    const savedProfile = localStorage.getItem("userProfile");
    if (savedProfile) {
      try {
        const parsedProfile = JSON.parse(savedProfile);
        setProfile(parsedProfile);
        setTempProfile(parsedProfile);
      } catch (error) {
        console.log("Error loading profile:", error);
      }
    }
  }, []);

  const textSize = elderMode ? "16px" : "14px";
  const titleSize = elderMode ? "24px" : "20px";
  const fontSize = elderMode ? "18px" : "16px";

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setTempProfile((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSave = () => {
    // Basic validation
    if (!tempProfile.name || !tempProfile.email) {
      setSaveMessage("❌ Name and Email are required");
      setTimeout(() => setSaveMessage(""), 3000);
      return;
    }

    // Email validation
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(tempProfile.email)) {
      setSaveMessage("❌ Invalid email address");
      setTimeout(() => setSaveMessage(""), 3000);
      return;
    }

    // Phone validation (if provided)
    if (tempProfile.phoneNumber && !/^[\d\s+\-()]{10,}$/.test(tempProfile.phoneNumber)) {
      setSaveMessage("❌ Invalid phone number format");
      setTimeout(() => setSaveMessage(""), 3000);
      return;
    }

    // Save to localStorage
    localStorage.setItem("userProfile", JSON.stringify(tempProfile));
    setProfile(tempProfile);
    setEditMode(false);
    setSaveMessage("✅ Profile saved successfully!");
    setTimeout(() => setSaveMessage(""), 3000);
  };

  const handleCancel = () => {
    setTempProfile(profile);
    setEditMode(false);
    setSaveMessage("");
  };

  return (
    <Card>
      <div style={{ padding: "20px" }}>
        {/* Header with Title and Edit Button */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: 20,
          }}
        >
          <h2
            style={{
              margin: 0,
              fontSize: titleSize,
              color: "#e8e8f0",
              fontWeight: 700,
            }}
          >
            👤 My Profile
          </h2>
          <Button
            onClick={() => {
              if (editMode) {
                handleCancel();
              } else {
                setEditMode(true);
              }
            }}
            variant={editMode ? "danger" : "primary"}
            style={{ padding: "8px 16px", fontSize: textSize }}
          >
            {editMode ? "Cancel" : "Edit Profile"}
          </Button>
        </div>

        {/* Save Message */}
        {saveMessage && (
          <div
            style={{
              padding: "12px 16px",
              borderRadius: 8,
              marginBottom: 16,
              background: saveMessage.includes("✅")
                ? "rgba(0, 208, 132, 0.2)"
                : "rgba(255, 51, 51, 0.2)",
              border: `2px solid ${
                saveMessage.includes("✅") ? "var(--success)" : "var(--error)"
              }`,
              color: saveMessage.includes("✅") ? "var(--success)" : "var(--error)",
              fontWeight: 700,
              fontSize: textSize,
            }}
          >
            {saveMessage}
          </div>
        )}

        {/* Profile Display Mode */}
        {!editMode ? (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
            {/* Name Field */}
            <div
              style={{
                padding: 16,
                borderRadius: 8,
                background: "rgba(255,255,255,0.05)",
                border: "1px solid rgba(255,255,255,0.1)",
              }}
            >
              <p style={{ margin: "0 0 8px 0", color: "var(--muted)", fontSize: textSize }}>
                <b>📝 Full Name</b>
              </p>
              <p
                style={{
                  margin: 0,
                  color: "#e8e8f0",
                  fontSize: fontSize,
                  fontWeight: 600,
                }}
              >
                {profile.name || "Not set"}
              </p>
            </div>

            {/* Email Field */}
            <div
              style={{
                padding: 16,
                borderRadius: 8,
                background: "rgba(255,255,255,0.05)",
                border: "1px solid rgba(255,255,255,0.1)",
              }}
            >
              <p style={{ margin: "0 0 8px 0", color: "var(--muted)", fontSize: textSize }}>
                <b>✉️ Email</b>
              </p>
              <p
                style={{
                  margin: 0,
                  color: "#e8e8f0",
                  fontSize: fontSize,
                  fontWeight: 600,
                  wordBreak: "break-all",
                }}
              >
                {profile.email || "Not set"}
              </p>
            </div>

            {/* User ID Field */}
            <div
              style={{
                padding: 16,
                borderRadius: 8,
                background: "rgba(255,255,255,0.05)",
                border: "1px solid rgba(255,255,255,0.1)",
              }}
            >
              <p style={{ margin: "0 0 8px 0", color: "var(--muted)", fontSize: textSize }}>
                <b>🆔 User ID</b>
              </p>
              <p
                style={{
                  margin: 0,
                  color: "#e8e8f0",
                  fontSize: fontSize,
                  fontWeight: 600,
                }}
              >
                {profile.userId || "Not set"}
              </p>
            </div>

            {/* Phone Number Field */}
            <div
              style={{
                padding: 16,
                borderRadius: 8,
                background: "rgba(255,255,255,0.05)",
                border: "1px solid rgba(255,255,255,0.1)",
              }}
            >
              <p style={{ margin: "0 0 8px 0", color: "var(--muted)", fontSize: textSize }}>
                <b>📱 Phone Number</b>
              </p>
              <p
                style={{
                  margin: 0,
                  color: "#e8e8f0",
                  fontSize: fontSize,
                  fontWeight: 600,
                }}
              >
                {profile.phoneNumber || "Not set"}
              </p>
            </div>

            {/* City Field */}
            <div
              style={{
                padding: 16,
                borderRadius: 8,
                background: "rgba(255,255,255,0.05)",
                border: "1px solid rgba(255,255,255,0.1)",
              }}
            >
              <p style={{ margin: "0 0 8px 0", color: "var(--muted)", fontSize: textSize }}>
                <b>🏙️ City</b>
              </p>
              <p
                style={{
                  margin: 0,
                  color: "#e8e8f0",
                  fontSize: fontSize,
                  fontWeight: 600,
                }}
              >
                {profile.city || "Not set"}
              </p>
            </div>

            {/* State Field */}
            <div
              style={{
                padding: 16,
                borderRadius: 8,
                background: "rgba(255,255,255,0.05)",
                border: "1px solid rgba(255,255,255,0.1)",
              }}
            >
              <p style={{ margin: "0 0 8px 0", color: "var(--muted)", fontSize: textSize }}>
                <b>📍 State</b>
              </p>
              <p
                style={{
                  margin: 0,
                  color: "#e8e8f0",
                  fontSize: fontSize,
                  fontWeight: 600,
                }}
              >
                {profile.state || "Not set"}
              </p>
            </div>
          </div>
        ) : (
          /* Profile Edit Mode */
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
            {/* Name Input */}
            <div>
              <label style={{ color: "var(--muted)", fontSize: textSize, display: "block", marginBottom: 8 }}>
                📝 Full Name *
              </label>
              <input
                type="text"
                name="name"
                value={tempProfile.name}
                onChange={handleInputChange}
                placeholder="Enter your full name"
                style={{
                  width: "100%",
                  padding: "10px 12px",
                  borderRadius: 6,
                  border: "1px solid rgba(255,255,255,0.2)",
                  background: "rgba(20, 20, 40, 0.8)",
                  color: "#e8e8f0",
                  fontSize: textSize,
                  boxSizing: "border-box",
                }}
              />
            </div>

            {/* Email Input */}
            <div>
              <label style={{ color: "var(--muted)", fontSize: textSize, display: "block", marginBottom: 8 }}>
                ✉️ Email *
              </label>
              <input
                type="email"
                name="email"
                value={tempProfile.email}
                onChange={handleInputChange}
                placeholder="your.email@example.com"
                style={{
                  width: "100%",
                  padding: "10px 12px",
                  borderRadius: 6,
                  border: "1px solid rgba(255,255,255,0.2)",
                  background: "rgba(20, 20, 40, 0.8)",
                  color: "#e8e8f0",
                  fontSize: textSize,
                  boxSizing: "border-box",
                }}
              />
            </div>

            {/* User ID Input */}
            <div>
              <label style={{ color: "var(--muted)", fontSize: textSize, display: "block", marginBottom: 8 }}>
                🆔 User ID
              </label>
              <input
                type="text"
                name="userId"
                value={tempProfile.userId}
                onChange={handleInputChange}
                placeholder="e.g., UID12345 or Employee ID"
                style={{
                  width: "100%",
                  padding: "10px 12px",
                  borderRadius: 6,
                  border: "1px solid rgba(255,255,255,0.2)",
                  background: "rgba(20, 20, 40, 0.8)",
                  color: "#e8e8f0",
                  fontSize: textSize,
                  boxSizing: "border-box",
                }}
              />
            </div>

            {/* Phone Input */}
            <div>
              <label style={{ color: "var(--muted)", fontSize: textSize, display: "block", marginBottom: 8 }}>
                📱 Phone Number
              </label>
              <input
                type="tel"
                name="phoneNumber"
                value={tempProfile.phoneNumber}
                onChange={handleInputChange}
                placeholder="e.g., +91 98765 43210"
                style={{
                  width: "100%",
                  padding: "10px 12px",
                  borderRadius: 6,
                  border: "1px solid rgba(255,255,255,0.2)",
                  background: "rgba(20, 20, 40, 0.8)",
                  color: "#e8e8f0",
                  fontSize: textSize,
                  boxSizing: "border-box",
                }}
              />
            </div>

            {/* City Input */}
            <div>
              <label style={{ color: "var(--muted)", fontSize: textSize, display: "block", marginBottom: 8 }}>
                🏙️ City
              </label>
              <input
                type="text"
                name="city"
                value={tempProfile.city}
                onChange={handleInputChange}
                placeholder="e.g., Mumbai, Delhi, Bangalore"
                style={{
                  width: "100%",
                  padding: "10px 12px",
                  borderRadius: 6,
                  border: "1px solid rgba(255,255,255,0.2)",
                  background: "rgba(20, 20, 40, 0.8)",
                  color: "#e8e8f0",
                  fontSize: textSize,
                  boxSizing: "border-box",
                }}
              />
            </div>

            {/* State Input */}
            <div>
              <label style={{ color: "var(--muted)", fontSize: textSize, display: "block", marginBottom: 8 }}>
                📍 State
              </label>
              <input
                type="text"
                name="state"
                value={tempProfile.state}
                onChange={handleInputChange}
                placeholder="e.g., Maharashtra, Karnataka"
                style={{
                  width: "100%",
                  padding: "10px 12px",
                  borderRadius: 6,
                  border: "1px solid rgba(255,255,255,0.2)",
                  background: "rgba(20, 20, 40, 0.8)",
                  color: "#e8e8f0",
                  fontSize: textSize,
                  boxSizing: "border-box",
                }}
              />
            </div>

            {/* Action Buttons */}
            <div
              style={{
                gridColumn: "1 / -1",
                display: "flex",
                gap: 12,
                marginTop: 8,
              }}
            >
              <Button
                onClick={handleSave}
                variant="success"
                style={{ flex: 1, fontSize: textSize, padding: "12px" }}
              >
                ✅ Save Profile
              </Button>
              <Button
                onClick={handleCancel}
                variant="secondary"
                style={{ flex: 1, fontSize: textSize, padding: "12px" }}
              >
                ❌ Cancel
              </Button>
            </div>
          </div>
        )}

        {/* Info Box */}
        <div
          style={{
            marginTop: 20,
            padding: 16,
            borderRadius: 8,
            background: "rgba(0, 212, 255, 0.1)",
            border: "1px solid rgba(0, 212, 255, 0.3)",
            fontSize: textSize,
            color: "var(--muted)",
          }}
        >
          <p style={{ margin: "0 0 8px 0", fontWeight: 700, color: "var(--accent-blue)" }}>
            ℹ️ Profile Information
          </p>
          <p style={{ margin: 0 }}>
            Your profile information is saved locally in your browser. This helps us provide personalized security alerts and better fraud detection for your region.
          </p>
        </div>
      </div>
    </Card>
  );
}
