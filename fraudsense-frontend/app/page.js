"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import FormField from "@/components/FormField";
import Button from "@/components/Button";
import Alert from "@/components/Alert";
import { signup, login, logout } from "@/utils/api";
import { validateEmail, validatePassword } from "@/utils/validation";

export default function Home() {
  const router = useRouter();
  const [isSignup, setIsSignup] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState(null);
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  const validateForm = () => {
    const newErrors = {};
    if (!email) newErrors.email = "Email is required";
    else if (!validateEmail(email)) newErrors.email = "Invalid email format";
    
    if (!password) newErrors.password = "Password is required";
    else if (!validatePassword(password)) newErrors.password = "Password must be at least 6 characters";
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async () => {
    setMessage(null);
    
    if (!validateForm()) return;

    setLoading(true);
    try {
      const data = isSignup 
        ? await signup(email, password)
        : await login(email, password);

      setMessage({ type: 'success', text: data.message || 'Success!' });
      
      if (data.access_token && !isSignup) {
        // JWT token received, redirect to dashboard
        setTimeout(() => router.push("/dashboard"), 1000);
      } else if (data.success && isSignup) {
        setEmail("");
        setPassword("");
        setTimeout(() => setIsSignup(false), 1500);
      }
    } catch (err) {
      setMessage({ type: 'error', text: err.message || "Network error" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      minHeight: "100vh",
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "center",
      padding: 24,
      background: "url('https://static.vecteezy.com/system/resources/thumbnails/000/680/503/small_2x/secure-digital-security-system-concept.jpg') center/cover no-repeat",
      backgroundColor: "#1a1a2e",
      position: "relative",
    }}>
      <div className="container" style={{ maxWidth: 520 }}>
      <div className="header">
        <div className="brand">
          <div className="logo">FS</div>
          <div>
            <div className="title">FraudSense AI</div>
            <div className="subtitle">Quick checks for suspicious messages</div>
          </div>
        </div>
        <div>
          <Button 
            variant="secondary" 
            onClick={() => { setIsSignup(!isSignup); setErrors({}); setMessage(null); }}
          >
            {isSignup ? "Switch to Login" : "Switch to Sign Up"}
          </Button>
        </div>
      </div>

      <div style={{ marginTop: 22 }}>
        <div style={{ marginBottom: 16, color: "var(--muted)", fontSize: 13, fontWeight: 500 }}>
          {isSignup ? "Create Account" : "Login"}
        </div>

        <FormField
          label="Email"
          type="email"
          placeholder="Enter your email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          error={errors.email}
          required
        />

        <FormField
          label="Password"
          type="password"
          placeholder="Enter your password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          error={errors.password}
          required
        />

        <Button 
          onClick={handleSubmit} 
          disabled={loading}
          style={{ width: "100%" }}
        >
          {loading ? "Loading..." : (isSignup ? "Sign Up" : "Login")}
        </Button>

        {message && (
          <div>
            <Alert type={message.type}>
              {message.text}
            </Alert>
            <div style={{ display: 'flex', gap: 10, marginTop: 12 }}>
              <Button 
                variant="secondary"
                onClick={() => {
                  const sampleEmail = "test@example.com";
                  const samplePassword = "Password123";
                  setEmail(sampleEmail);
                  setPassword(samplePassword);
                }}
                style={{ flex: 1 }}
              >
                Sample
              </Button>
              <Button 
                variant="secondary"
                onClick={() => {
                  setMessage(null);
                  setEmail("");
                  setPassword("");
                }}
                style={{ flex: 1 }}
              >
                Clear
              </Button>
            </div>
          </div>
        )}
      </div>

      <div style={{ marginTop: 18, fontSize: 13, color: "var(--muted)" }}>
        Tip: Visit the <Link href="/dashboard" style={{ color: 'var(--orange-light)', fontWeight: 700 }}>Dashboard</Link> to analyze messages.
      </div>
      </div>
    </div>
  );
}
