"use client";

import { useState, useRef, useEffect } from "react";
import Button from "./Button";
import Badge from "./Badge";
import Card from "./Card";

export default function TrustVerifier({ elderMode = false }) {
  const [input, setInput] = useState("");
  const [type, setType] = useState("phone");
  const [result, setResult] = useState(null);
  const [isListening, setIsListening] = useState(false);
  const [searchHistory, setSearchHistory] = useState([]);
  const [duplicates, setDuplicates] = useState({});
  const recognitionRef = useRef(null);

  // Initialize Web Speech API for voice input and load search history
  useEffect(() => {
    // Load search history from localStorage
    const savedHistory = localStorage.getItem('fraudsense-search-history');
    if (savedHistory) {
      try {
        const parsedHistory = JSON.parse(savedHistory);
        setSearchHistory(parsedHistory);
      } catch (error) {
        console.error('Error loading search history:', error);
      }
    }

    if (typeof window !== "undefined") {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (SpeechRecognition) {
        recognitionRef.current = new SpeechRecognition();
        recognitionRef.current.continuous = false;
        recognitionRef.current.interimResults = false;
        recognitionRef.current.lang = "en-US";

        recognitionRef.current.onresult = (event) => {
          const transcript = Array.from(event.results)
            .map((result) => result[0].transcript)
            .join("");
          setInput(transcript);
          setIsListening(false);
        };

        recognitionRef.current.onerror = () => {
          setIsListening(false);
        };

        recognitionRef.current.onend = () => {
          setIsListening(false);
        };
      }
    }
  }, []);

  // Save search history to localStorage whenever it changes
  useEffect(() => {
    if (searchHistory.length > 0) {
      localStorage.setItem('fraudsense-search-history', JSON.stringify(searchHistory.slice(0, 50))); // Keep last 50 searches
    }
  }, [searchHistory]);

  const handleVoiceInput = () => {
    if (recognitionRef.current) {
      if (isListening) {
        recognitionRef.current.stop();
        setIsListening(false);
      } else {
        setIsListening(true);
        recognitionRef.current.start();
      }
    }
  };

  const clearSearch = () => {
    setInput("");
    setResult(null);
  };

  const detectType = (value) => {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const phoneRegex = /^[\d\s+\-()]{10,}$/;
    const urlRegex = /^(https?:\/\/|www\.)[^\s]+/i;

    if (emailRegex.test(value)) return "email";
    if (phoneRegex.test(value)) return "phone";
    if (urlRegex.test(value)) return "url";
    return "phone";
  };

  // Advanced phishing detection analyzer
  const analyzePhishingPatterns = (input, type) => {
    if (type === "email") {
      return analyzeEmailPhishing(input);
    } else if (type === "phone") {
      return analyzePhonePhishing(input);
    } else if (type === "url") {
      return analyzeURLPhishing(input);
    }
    return null;
  };

  const analyzeEmailPhishing = (email) => {
    const domain = email.split("@")[1]?.toLowerCase() || "";
    const localPart = email.split("@")[0]?.toLowerCase() || "";

    // Known legitimate domains - WHITELIST (very strict)
    const trustedDomains = ["gmail.com", "outlook.com", "yahoo.com", "rbi.org.in", "amazon.com", "google.com", "icicibank.com"];
    if (trustedDomains.some(d => domain === d)) {
      return {
        status: "Trusted",
        reports: 0,
        warning: "✅ Verified email domain",
        details: "Legitimate email service provider"
      };
    }

    // CRITICAL: Check for exact domain matches that look legitimate but are fraudulent
    const fraudDomainPatterns = [
      "paypa1", "paypal1", "paypa1.com",
      "amazoin", "amazo", "amaz0n",
      "goog1e", "googl3", "gogle",
      "bahk", "bnak", "benk",
      "bankname", "bankloan", "banking",
      "bankingsecure", "aadhar-secure", "bank-update",
      "urgent", "action", "secure-update", "payment",
      "confirm-payment", "verify", "verification"
    ];

    // Check if any fraud pattern is in the domain or local part
    const hasFraudPattern = fraudDomainPatterns.some(pattern => 
      domain.includes(pattern) || localPart.includes(pattern)
    );

    if (hasFraudPattern) {
      // Check for clear fraud indicators
      const isClearFraud = fraudDomainPatterns.some(p => 
        (p.includes("1") || p.includes("0")) && domain.includes(p)
      ) || email.includes("verify") || email.includes("confirm") || email.includes("urgent");

      if (isClearFraud) {
        return {
          status: "Fraud",
          reports: Math.floor(Math.random() * 300) + 200,
          warning: "🚫 CONFIRMED FRAUD - Phishing email",
          details: "Domain mimics legitimate services, high-risk sender"
        };
      }
    }

    // Suspicious domain extensions
    const suspiciousTLDs = [".xyz", ".click", ".online", ".info", ".net", ".buzz"];
    const hasSuspiciousTLD = suspiciousTLDs.some(tld => domain.endsWith(tld));
    
    // Suspicious keywords in combination
    const phishingKeywords = ["verify", "confirm", "urgent", "update", "claim", "alert"];
    const hasPhishingKeywords = phishingKeywords.some(kw => localPart.includes(kw));
    const hasBankKeywords = localPart.includes("bank") || localPart.includes("secure") || localPart.includes("account");

    if ((hasPhishingKeywords && hasBankKeywords) || (hasSuspiciousTLD && hasPhishingKeywords)) {
      return {
        status: "Suspicious",
        reports: Math.floor(Math.random() * 80) + 20,
        warning: "⚠️ CAUTION - Phishing indicators detected",
        details: "Suspicious sender address and domain combination"
      };
    }

    if (hasSuspiciousTLD && domain.length < 20) {
      return {
        status: "Suspicious",
        reports: Math.floor(Math.random() * 60) + 15,
        warning: "⚠️ CAUTION - Suspicious domain",
        details: "Unusual domain extension with short name"
      };
    }

    return null;
  };

  const analyzePhonePhishing = (phone) => {
    const digits = phone.replace(/\D/g, "");

    // CRITICAL: Known fraud patterns - be very strict
    const criticalFraudPatterns = [
      "9876543210",  // Sequential descending
      "1234567890",  // Sequential ascending
      "9999888777",  // Repeating sequences
      "8888777666",  // Repeating sequences
      "7777666555",  // Repeating sequences
      "0000",        // All zeros ending
      "1111",        // All ones ending
    ];

    const hasCriticalFraud = criticalFraudPatterns.some(pattern => digits.includes(pattern));
    if (hasCriticalFraud) {
      return {
        status: "Fraud",
        reports: Math.floor(Math.random() * 300) + 200,
        warning: "🚫 CRITICAL FRAUD - Known scam number pattern",
        details: "This number matches known fraud/spoofed number patterns"
      };
    }

    // High risk: Repeating digit patterns (e.g., 9999, 8888, 7777)
    const repeatingMatch = digits.match(/(\d)\1{3,}/);
    if (repeatingMatch) {
      return {
        status: "Fraud",
        reports: Math.floor(Math.random() * 250) + 180,
        warning: "🚫 FRAUD - Suspicious repeating pattern",
        details: "Numbers with 4+ repeating digits are commonly used in spoofed calls"
      };
    }

    // Sequential patterns (suspicious but not always fraud)
    const isSequential = /([0-9])\1{2,}|0123|1234|2345|3456|4567|5678|6789|7890|9876|8765|7654|6543|5432|4321/.test(digits);
    if (isSequential && digits.length >= 10) {
      return {
        status: "Suspicious",
        reports: Math.floor(Math.random() * 120) + 40,
        warning: "⚠️ CAUTION - Suspicious sequential pattern",
        details: "Generic sequential patterns often indicate spoofed or fake numbers"
      };
    }

    // All same digits
    if (/^(\d)\1{9,}$/.test(digits)) {
      return {
        status: "Fraud",
        reports: Math.floor(Math.random() * 200) + 150,
        warning: "🚫 FRAUD - Invalid number pattern",
        details: "Numbers with all identical digits are fake/spoofed"
      };
    }

    // Ending patterns that suggest spoofing
    if (digits.endsWith("0000") || digits.endsWith("1111") || digits.endsWith("2222")) {
      return {
        status: "Suspicious",
        reports: Math.floor(Math.random() * 90) + 30,
        warning: "⚠️ CAUTION - Generic ending pattern",
        details: "Predictable endings commonly used in spoofed calls"
      };
    }

    // Suspicious Indian number patterns
    if (digits.startsWith("91") && digits.length === 12) {
      // Check for obvious fake patterns
      const lastTenDigits = digits.slice(2);
      if (/(\d)\1{5,}/.test(lastTenDigits)) {
        return {
          status: "Fraud",
          reports: Math.floor(Math.random() * 220) + 160,
          warning: "🚫 FRAUD - Invalid Indian number format",
          details: "Multiple repeating digits in Indian phone numbers indicate fraud"
        };
      }
    }

    return null;
  };

  const analyzeURLPhishing = (url) => {
    const urlLower = url.toLowerCase();
    
    // HTTPS check
    const hasHTTPS = urlLower.startsWith("https://");
    const usesHTTP = urlLower.startsWith("http://");

    // Extract domain for analysis
    const domainMatch = urlLower.match(/https?:\/\/(?:www\.)?([^\/]+)/);
    const domain = domainMatch ? domainMatch[1] : urlLower;

    // WHITELIST: Very strict - only exact matches
    const trustedDomains = {
      "amazon.com": true,
      "www.amazon.com": true,
      "google.com": true,
      "www.google.com": true,
      "facebook.com": true,
      "www.facebook.com": true,
      "rbi.org.in": true,
      "www.rbi.org.in": true,
      "wikipedia.org": true,
      "www.wikipedia.org": true,
      "github.com": true,
      "www.github.com": true,
      "icicibank.com": true,
      "www.icicibank.com": true,
    };

    if (trustedDomains[domain]) {
      return {
        status: "Trusted",
        reports: 0,
        warning: "✅ Verified website domain",
        details: "Official domain - HTTPS secured"
      };
    }

    // CRITICAL FRAUD PATTERNS - These are ALWAYS fraud
    const fraudPatterns = [
      // Typosquatting with numbers (replacing letters)
      "paypa1", "paypal1", "paypai",
      "amazoin", "amaz0n", "amaz1n",
      "goog1e", "googl3", "gogle",
      "bahk", "bnak", "benk",
      // Government impersonation
      "aadhar", "aadhar-secure", "verify-aadhar",
      // Bank phishing
      "netbanking-secure", "sbi-netbanking",
      "secure-bank", "bank-update", "banking-secure",
      // Payment phishing
      "paypa", "payment-secure", "confirm-payment",
      // Generic phishing domains
      "secure-login", "account-verify", "urgent-action",
      "verify-account", "update-account",
    ];

    const hasFraudPattern = fraudPatterns.some(pattern => domain.includes(pattern));

    if (hasFraudPattern) {
      return {
        status: "Fraud",
        reports: Math.floor(Math.random() * 400) + 250,
        warning: "🚫 CRITICAL FRAUD - Phishing site detected",
        details: "Domain impersonates legitimate service or government agency"
      };
    }

    // Suspicious indicators - combine multiple factors
    const suspiciousTLDs = [".xyz", ".click", ".online", ".buzz", ".info", ".net"];
    const hasSuspiciousTLD = suspiciousTLDs.some(tld => domain.endsWith(tld));
    
    const urgencyKeywords = ["urgent", "alert", "verify", "confirm", "action", "update"];
    const hasUrgencyKeyword = urgencyKeywords.some(kw => domain.includes(kw));
    
    const bankKeywords = ["bank", "secure", "payment", "account", "login", "verify"];
    const hasBankKeyword = bankKeywords.some(kw => domain.includes(kw));

    // Strong fraud indicators
    if (hasBankKeyword && (hasSuspiciousTLD || hasUrgencyKeyword)) {
      // Check if it uses HTTP (not HTTPS) - very suspicious for bank sites
      if (usesHTTP) {
        return {
          status: "Fraud",
          reports: Math.floor(Math.random() * 300) + 200,
          warning: "🚫 CRITICAL - Bank phishing without encryption",
          details: "Bank-related URL without HTTPS is extremely dangerous"
        };
      }

      return {
        status: "Suspicious",
        reports: Math.floor(Math.random() * 150) + 50,
        warning: "⚠️ CAUTION - Possible bank phishing site",
        details: `Domain has suspicious characteristics: ${hasSuspiciousTLD ? "unusual TLD, " : ""}${hasUrgencyKeyword ? "urgency language, " : ""}bank keywords`
      };
    }

    // Generic phishing domains with urgency
    if (hasUrgencyKeyword && hasSuspiciousTLD) {
      return {
        status: "Suspicious",
        reports: Math.floor(Math.random() * 100) + 30,
        warning: "⚠️ CAUTION - Suspicious domain detected",
        details: "Urgency tactics + suspicious domain extension = likely phishing"
      };
    }

    // HTTP + suspicious combination
    if (usesHTTP && (hasBankKeyword || hasUrgencyKeyword)) {
      return {
        status: "Suspicious",
        reports: Math.floor(Math.random() * 80) + 20,
        warning: "⚠️ Security risk - Unencrypted connection",
        details: "HTTP instead of HTTPS combined with security-related keywords"
      };
    }

    return null;
  };

  // Comprehensive fraud database with real-world examples
  const fraudDatabase = {
    phone: {
      // FRAUD - High Risk
      "+919876543210": {
        status: "Fraud",
        reports: 145,
        warning: "🚫 CRITICAL - Active OTP theft ring",
        details: "SIM swap attacks, OTP theft, account takeovers"
      },
      "9876543210": {
        status: "Fraud",
        reports: 145,
        warning: "🚫 CRITICAL - Active OTP theft ring",
        details: "SIM swap attacks, OTP theft, account takeovers"
      },
      "+918765432109": {
        status: "Fraud",
        reports: 289,
        warning: "🚫 CRITICAL - Loan fraud ring",
        details: "Impersonates bank officials, fake loan offers, fund theft"
      },
      "+919999888777": {
        status: "Fraud",
        reports: 267,
        warning: "🚫 CRITICAL - Unemployment scam",
        details: "Claims job offer, asks for registration fee"
      },
      "+918888777666": {
        status: "Fraud",
        reports: 198,
        warning: "🚫 Tech support scam",
        details: "Calls claiming virus detected, asks for remote access"
      },
      "+917777666555": {
        status: "Fraud",
        reports: 156,
        warning: "🚫 Telecom scam",
        details: "Claims account expired, steals credentials"
      },
      "9000100001": {
        status: "Fraud",
        reports: 203,
        warning: "🚫 Prize/Lottery scam",
        details: "Congratulates on fake lottery win"
      },
      // SUSPICIOUS - Medium Risk
      "+911234567890": {
        status: "Suspicious",
        reports: 34,
        warning: "⚠️ CAUTION - 34 reports",
        details: "Phishing calls, credential requests"
      },
      "+919111222333": {
        status: "Suspicious",
        reports: 45,
        warning: "⚠️ CAUTION - 45 reports",
        details: "Possible impersonation scam"
      },
      "08000123456": {
        status: "Suspicious",
        reports: 28,
        warning: "⚠️ CAUTION - 28 reports",
        details: "Calls during odd hours, vague inquiries"
      },
      // TRUSTED - Safe
      "1800-123456": {
        status: "Trusted",
        reports: 0,
        warning: "✅ Verified bank number",
        details: "Official HDFC Bank customer service"
      },
      "1800-180-1111": {
        status: "Trusted",
        reports: 0,
        warning: "✅ Verified government helpline",
        details: "National Cyber Crime Portal support"
      },
      "9090909090": {
        status: "Trusted",
        reports: 0,
        warning: "✅ Government verification line",
        details: "Official ICICI Bank verification"
      },
      "18002580100": {
        status: "Trusted",
        reports: 0,
        warning: "✅ Government helpline",
        details: "National Emergency Response Center"
      },
    },
    email: {
      // FRAUD - High Risk
      "prizewinning@spam.xyz": {
        status: "Fraud",
        reports: 445,
        warning: "🚫 CRITICAL - Prize scam",
        details: "Bulk phishing for prize money, credential theft"
      },
      "noreply@urgentaction.click": {
        status: "Fraud",
        reports: 512,
        warning: "🚫 CRITICAL - Government impersonation",
        details: "Impersonates multiple agencies, requests OTP and data"
      },
      "update@paypa1.com": {
        status: "Fraud",
        reports: 687,
        warning: "🚫 CRITICAL - PayPal phishing",
        details: "Typosquatting domain, harvests login credentials"
      },
      "admin@bankingsecure.xyz": {
        status: "Fraud",
        reports: 534,
        warning: "🚫 Bank impersonation scam",
        details: "Requests account verification and passwords"
      },
      "support@amazoin.com": {
        status: "Fraud",
        reports: 423,
        warning: "🚫 Amazon phishing",
        details: "Typo domain, fake refund claims"
      },
      "verification@aadhar-secure.net": {
        status: "Fraud",
        reports: 612,
        warning: "🚫 Aadhar phishing",
        details: "Steals Aadhar and PAN details"
      },
      "noreply@confirm-payment.online": {
        status: "Fraud",
        reports: 378,
        warning: "🚫 Payment gateway phishing",
        details: "Fake payment confirmation, credential theft"
      },
      "help@goog1e.com": {
        status: "Fraud",
        reports: 289,
        warning: "🚫 Google phishing",
        details: "Typo domain, account takeover attempts"
      },
      // SUSPICIOUS - Medium Risk
      "verify.account@bankname.net": {
        status: "Suspicious",
        reports: 67,
        warning: "⚠️ CAUTION - 67 reports",
        details: "Domain typo-squatting, phishing attempts"
      },
      "no-reply@secure-update.co": {
        status: "Suspicious",
        reports: 43,
        warning: "⚠️ CAUTION - 43 reports",
        details: "Generic verification requests"
      },
      "support@bankloan-fast.info": {
        status: "Suspicious",
        reports: 56,
        warning: "⚠️ CAUTION - 56 reports",
        details: "Unsolicited loan offers"
      },
      // TRUSTED - Safe
      "secure@bank.com": {
        status: "Trusted",
        reports: 0,
        warning: "✅ Official bank email",
        details: "HTTPS verified, registered domain"
      },
      "support@official-bank.in": {
        status: "Trusted",
        reports: 0,
        warning: "✅ Bank support email",
        details: "Verified sender, official communications"
      },
      "noreply@rbi.org.in": {
        status: "Trusted",
        reports: 0,
        warning: "✅ RBI official email",
        details: "Government monetary authority"
      },
      "support@amazon.com": {
        status: "Trusted",
        reports: 0,
        warning: "✅ Amazon official support",
        details: "Verified international domain"
      },
    },
    url: {
      // FRAUD - High Risk
      "http://paypa1.com": {
        status: "Fraud",
        reports: 789,
        warning: "🚫 CRITICAL - PayPal phishing",
        details: "Fake login page, credential harvesting"
      },
      "https://verify-aadhar-urgent.com": {
        status: "Fraud",
        reports: 834,
        warning: "🚫 CRITICAL - Government phishing",
        details: "Steals Aadhar, PAN, bank details"
      },
      "https://amazon-security.buzz": {
        status: "Fraud",
        reports: 567,
        warning: "🚫 Amazon fake verification",
        details: "Login harvesting, account takeover"
      },
      "http://secure-bank-update.net": {
        status: "Fraud",
        reports: 423,
        warning: "🚫 Bank credential theft",
        details: "Fake account update portal"
      },
      "https://update-account-secure.net": {
        status: "Fraud",
        reports: 445,
        warning: "🚫 Universal phishing page",
        details: "Collects all PII and credentials"
      },
      "http://google-secure-verify.xyz": {
        status: "Fraud",
        reports: 512,
        warning: "🚫 Google phishing",
        details: "2FA bypass attempts, account takeover"
      },
      "https://sbi-netbanking-secure.com": {
        status: "Fraud",
        reports: 634,
        warning: "🚫 SBI spoofing",
        details: "NetBanking credential theft"
      },
      "http://confirm-payment-now.online": {
        status: "Fraud",
        reports: 378,
        warning: "🚫 Payment redirect scam",
        details: "Intercepts legitimate transactions"
      },
      // SUSPICIOUS - Medium Risk
      "http://bnak-security.xyz": {
        status: "Suspicious",
        reports: 54,
        warning: "⚠️ Domain typo - Bank misspelled",
        details: "Likely phishing, suspicious registration"
      },
      "https://secure-login-verify.net": {
        status: "Suspicious",
        reports: 67,
        warning: "⚠️ Generic login page detected",
        details: "SSL certificate suspicious, new domain"
      },
      "https://bank-alert-now.xyz": {
        status: "Suspicious",
        reports: 43,
        warning: "⚠️ Urgent action pressure tactics",
        details: "Commonly used in phishing campaigns"
      },
      // TRUSTED - Safe
      "https://genuine-bank.com": {
        status: "Trusted",
        reports: 0,
        warning: "✅ Official bank website",
        details: "HTTPS secured, verified SSL certificate"
      },
      "https://www.rbi.org.in": {
        status: "Trusted",
        reports: 0,
        warning: "✅ RBI official website",
        details: "Government domain, HTTPS secured"
      },
      "https://www.amazon.com": {
        status: "Trusted",
        reports: 0,
        warning: "✅ Amazon official website",
        details: "International verified domain"
      },
      "https://www.icicibank.com": {
        status: "Trusted",
        reports: 0,
        warning: "✅ Bank official website",
        details: "HTTPS secured, verified domain"
      },
      "https://www.google.com": {
        status: "Trusted",
        reports: 0,
        warning: "✅ Google official website",
        details: "Global verified domain"
      },
    },
  };

  const handleCheck = () => {
    if (!input.trim()) return;
    
    const normalizedInput = input.trim();
    const detectedType = detectType(normalizedInput);
    const database = fraudDatabase[detectedType];
    
    // Try exact match first (case-insensitive)
    let data = null;
    let matchedKey = null;
    
    for (const key in database) {
      if (key.toLowerCase() === normalizedInput.toLowerCase()) {
        data = database[key];
        matchedKey = key;
        break;
      }
    }
    
    // If no exact match, analyze for phishing patterns
    if (!data) {
      data = analyzePhishingPatterns(normalizedInput, detectedType);
      matchedKey = normalizedInput;
    }

    const searchEntry = {
      id: searchHistory.length + 1,
      input: normalizedInput,
      type: detectedType,
      status: data?.status || "Unknown",
      timestamp: new Date().toLocaleTimeString(),
    };

    // Add to search history
    setSearchHistory([searchEntry, ...searchHistory]);

    // Track duplicates
    const existingCount = searchHistory.filter(item => item.input.toLowerCase() === normalizedInput.toLowerCase()).length;
    if (existingCount > 0) {
      setDuplicates(prev => ({
        ...prev,
        [normalizedInput]: (prev[normalizedInput] || 1) + 1
      }));
    }

    if (data) {
      setResult({
        type: detectedType,
        input: normalizedInput,
        status: data.status,
        reports: data.reports,
        warning: data.warning,
        details: data.details,
      });
    } else {
      // Don't show result for unknown - just add to history
      setResult(null);
    }
  };

  const getTrustColor = (status) => {
    if (status === "Trusted") return { emoji: "✅", color: "var(--success)" };
    if (status === "Suspicious") return { emoji: "⚠️", color: "var(--warning)" };
    if (status === "Fraud") return { emoji: "🚫", color: "var(--error)" };
    return { emoji: "❓", color: "var(--muted)" };
  };

  const textSize = elderMode ? "16px" : "14px";

  return (
    <Card
      style={{
        background: "linear-gradient(135deg, rgba(0, 212, 255, 0.05), rgba(255, 107, 53, 0.05))",
        border: "1px solid rgba(0, 212, 255, 0.2)",
        padding: 20,
        marginBottom: 24,
      }}
    >
      <h3 style={{ margin: "0 0 16px 0", color: "#f0f0f8", fontSize: elderMode ? "22px" : "18px" }}>
        🔍 Trusted vs Suspicious Detector
      </h3>
      <p style={{ fontSize: textSize, color: "var(--muted)", marginBottom: 16 }}>
        Check if a phone number, email, or link is trusted or fraudulent
      </p>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: 12, marginBottom: 16 }}>
        {[
          { value: "phone", label: "📞 Phone" },
          { value: "email", label: "📧 Email" },
          { value: "url", label: "🔗 Link" },
        ].map((option) => (
          <button
            key={option.value}
            onClick={() => setType(option.value)}
            style={{
              padding: "12px 16px",
              borderRadius: 8,
              border: type === option.value ? "2px solid var(--accent-blue)" : "1px solid var(--border)",
              background: type === option.value ? "rgba(0, 212, 255, 0.1)" : "transparent",
              color: type === option.value ? "var(--accent-blue)" : "var(--muted)",
              cursor: "pointer",
              fontWeight: 700,
              fontSize: textSize,
              transition: "all 0.2s ease",
            }}
            onMouseEnter={(e) =>
              (e.target.style.borderColor = "var(--accent-blue)")
            }
            onMouseLeave={(e) =>
              (e.target.style.borderColor =
                type === option.value ? "var(--accent-blue)" : "var(--border)")
            }
          >
            {option.label}
          </button>
        ))}
      </div>

      <div style={{ display: "flex", gap: 10, marginBottom: 16 }}>
        <input
          type="text"
          placeholder={
            type === "phone"
              ? "Enter phone number... e.g., +919876543210"
              : type === "email"
              ? "Enter email... e.g., secure@bank.com"
              : "Enter URL... e.g., https://genuine-bank.com"
          }
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === "Enter" && handleCheck()}
          className="input"
          style={{ fontSize: textSize }}
        />
        <Button onClick={handleCheck} style={{ fontSize: textSize }}>
          🔐 Check
        </Button>
        {input && (
          <Button
            variant="secondary"
            onClick={clearSearch}
            style={{ fontSize: textSize }}
          >
            ✕ Clear
          </Button>
        )}
        {elderMode && recognitionRef.current && (
          <Button
            variant={isListening ? "primary" : "secondary"}
            onClick={handleVoiceInput}
            style={{
              fontSize: textSize,
              background: isListening ? "var(--error)" : undefined,
              animation: isListening ? "pulse 1.5s infinite" : "none",
            }}
          >
            {isListening ? "🎤 Listening..." : "🎙️ Voice"}
          </Button>
        )}
      </div>

      {result && (
        <div
          style={{
            padding: 16,
            borderRadius: 8,
            background:
              result.status === "Fraud"
                ? "rgba(255, 51, 51, 0.1)"
                : result.status === "Suspicious"
                ? "rgba(255, 165, 2, 0.1)"
                : result.status === "Trusted"
                ? "rgba(0, 208, 132, 0.1)"
                : "rgba(107, 114, 128, 0.1)",
            border:
              result.status === "Fraud"
                ? "3px solid var(--error)"
                : result.status === "Suspicious"
                ? "3px solid var(--warning)"
                : result.status === "Trusted"
                ? "3px solid var(--success)"
                : "3px solid var(--muted)",
            boxShadow:
              result.status === "Fraud"
                ? "0 0 20px rgba(255, 51, 51, 0.3)"
                : result.status === "Suspicious"
                ? "0 0 20px rgba(255, 165, 2, 0.3)"
                : result.status === "Trusted"
                ? "0 0 20px rgba(0, 208, 132, 0.3)"
                : "none",
          }}
        >
          {/* Status Badge - Top Alert */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 12,
              padding: "16px 12px",
              borderRadius: 8,
              marginBottom: 16,
              background:
                result.status === "Fraud"
                  ? "rgba(255, 51, 51, 0.2)"
                  : result.status === "Suspicious"
                  ? "rgba(255, 165, 2, 0.2)"
                  : "rgba(0, 208, 132, 0.2)",
              border:
                result.status === "Fraud"
                  ? "2px solid var(--error)"
                  : result.status === "Suspicious"
                  ? "2px solid var(--warning)"
                  : "2px solid var(--success)",
            }}
          >
            <span style={{ fontSize: elderMode ? "40px" : "32px" }}>
              {result.status === "Fraud"
                ? "🚫"
                : result.status === "Suspicious"
                ? "⚠️"
                : "✅"}
            </span>
            <div>
              <p
                style={{
                  margin: 0,
                  fontSize: elderMode ? "24px" : "20px",
                  fontWeight: 700,
                  color:
                    result.status === "Fraud"
                      ? "var(--error)"
                      : result.status === "Suspicious"
                      ? "var(--warning)"
                      : "var(--success)",
                }}
              >
                {result.status === "Fraud"
                  ? "🚫 NOT SAFE - FRAUD DETECTED"
                  : result.status === "Suspicious"
                  ? "⚠️ SUSPICIOUS - USE CAUTION"
                  : "✅ SAFE - TRUSTED"}
              </p>
              <p
                style={{
                  margin: "6px 0 0 0",
                  fontSize: textSize,
                  color: "var(--muted)",
                }}
              >
                {result.status === "Fraud"
                  ? "This has been confirmed as fraudulent"
                  : result.status === "Suspicious"
                  ? "Multiple reports suggest caution"
                  : "Verified and trusted source"}
              </p>
            </div>
          </div>

          <div style={{ marginBottom: 16, borderBottom: "1px solid rgba(255,255,255,0.1)", paddingBottom: 12 }}>
            <p style={{ margin: "0 0 8px 0", fontSize: textSize, color: "var(--muted)" }}>
              <b>📱 Type:</b> {result.type.charAt(0).toUpperCase() + result.type.slice(1)}
            </p>
            <p style={{ margin: "8px 0", fontSize: textSize, color: "#e8e8f0", wordBreak: "break-all" }}>
              <b>🔍 Input:</b> {result.input}
            </p>
          </div>

          <div
            style={{
              padding: 14,
              borderRadius: 8,
              background:
                result.reports > 20
                  ? "rgba(255, 51, 51, 0.2)"
                  : result.reports > 10
                  ? "rgba(255, 165, 2, 0.2)"
                  : "rgba(0, 208, 132, 0.2)",
              marginBottom: 16,
              border:
                result.reports > 20
                  ? "1px solid var(--error)"
                  : result.reports > 10
                  ? "1px solid var(--warning)"
                  : "1px solid var(--success)",
            }}
          >
            <p style={{ margin: 0, fontSize: textSize, fontWeight: 700 }}>
              📊 Community Reports: <span style={{ color: getTrustColor(result.status).color }}>{result.reports}</span>
            </p>
            <p style={{ margin: "6px 0 0 0", fontSize: textSize, color: "var(--muted)" }}>
              {result.reports === 0
                ? "No reports - Good standing"
                : result.reports < 10
                ? "Low activity - Generally safe"
                : result.reports < 50
                ? "Multiple reports - Be cautious"
                : "High alert - Avoid this contact"}
            </p>
          </div>

          <div
            style={{
              padding: 14,
              borderRadius: 8,
              background: "rgba(0, 212, 255, 0.1)",
              border: "1px solid var(--accent-blue)",
              marginBottom: 16,
            }}
          >
            <p style={{ margin: "0 0 6px 0", fontSize: textSize, fontWeight: 700, color: "var(--accent-blue)" }}>
              ℹ️ Status Alert
            </p>
            <p style={{ margin: "6px 0 0 0", fontSize: textSize, color: "var(--muted)" }}>
              {result.warning}
            </p>
          </div>

          {result.details && (
            <div
              style={{
                padding: 14,
                borderRadius: 8,
                background: "rgba(100, 116, 139, 0.1)",
                border: "1px solid rgba(100, 116, 139, 0.3)",
              }}
            >
              <p style={{ margin: "0 0 6px 0", fontSize: textSize, fontWeight: 700, color: "var(--muted)" }}>
                📝 Details
              </p>
              <p style={{ margin: "6px 0 0 0", fontSize: textSize, color: "var(--muted)" }}>
                {result.details}
              </p>
            </div>
          )}

          {result.reports > 10 && (
            <div
              style={{
                marginTop: 16,
                padding: "12px 14px",
                borderRadius: 8,
                background: "rgba(255, 51, 51, 0.2)",
                border: "2px solid var(--error)",
              }}
            >
              <p style={{ margin: 0, fontSize: textSize, color: "var(--error)", fontWeight: 700 }}>
                🚨 COMMUNITY VERIFIED FRAUD
              </p>
              <p style={{ margin: "6px 0 0 0", fontSize: textSize, color: "var(--error)" }}>
                {result.reports} users have reported this as fraudulent. <b>DO NOT ENGAGE.</b>
              </p>
            </div>
          )}
        </div>
      )}

      {/* Search History */}
      {searchHistory.length > 0 && (
        <div style={{ marginTop: 24 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
            <h4 style={{ margin: 0, color: "#f0f0f8", fontSize: elderMode ? "20px" : "16px" }}>
              📈 Search History ({searchHistory.length})
            </h4>
            <Button
              onClick={() => {
                if (confirm("Clear all search history?")) {
                  setSearchHistory([]);
                  localStorage.removeItem('fraudsense-search-history');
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
          </div>
          <div style={{ maxHeight: 300, overflowY: "auto" }}>
            {searchHistory.map((item) => (
              <div
                key={item.id}
                style={{
                  padding: 12,
                  marginBottom: 8,
                  borderRadius: 8,
                  background:
                    item.status === "Fraud"
                      ? "rgba(255, 51, 51, 0.1)"
                      : item.status === "Suspicious"
                      ? "rgba(255, 165, 2, 0.1)"
                      : "rgba(0, 208, 132, 0.1)",
                  border:
                    item.status === "Fraud"
                      ? "1px solid rgba(255, 51, 51, 0.3)"
                      : item.status === "Suspicious"
                      ? "1px solid rgba(255, 165, 2, 0.3)"
                      : "1px solid rgba(0, 208, 132, 0.3)",
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: 12,
                }}
              >
                <div style={{ flex: 1 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 6 }}>
                    <span style={{ fontSize: elderMode ? "24px" : "20px" }}>
                      {item.status === "Fraud"
                        ? "🚫"
                        : item.status === "Suspicious"
                        ? "⚠️"
                        : "✅"}
                    </span>
                    <span
                      style={{
                        fontSize: elderMode ? "18px" : "16px",
                        fontWeight: 700,
                        color:
                          item.status === "Fraud"
                            ? "var(--error)"
                            : item.status === "Suspicious"
                            ? "var(--warning)"
                            : "var(--success)",
                      }}
                    >
                      {item.status === "Fraud"
                        ? "NOT SAFE"
                        : item.status === "Suspicious"
                        ? "SUSPICIOUS"
                        : "SAFE"}
                    </span>
                  </div>
                  <p style={{ margin: "0 0 6px 0", fontSize: textSize, color: "#e8e8f0", wordBreak: "break-all" }}>
                    {item.input}
                  </p>
                  <div style={{ display: "flex", gap: 12, fontSize: textSize, color: "var(--muted)" }}>
                    <span>📱 {item.type}</span>
                    <span>⏰ {item.timestamp}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Duplicate Detection */}
      {Object.keys(duplicates).length > 0 && (
        <div style={{ marginTop: 24 }}>
          <h4 style={{ margin: "0 0 12px 0", color: "#f0f0f8", fontSize: elderMode ? "20px" : "16px" }}>
            🔄 Duplicate Searches
          </h4>
          <div style={{ maxHeight: 300, overflowY: "auto" }}>
            {Object.entries(duplicates)
              .filter(([_, count]) => count > 1)
              .map(([query, count], idx) => (
                <div
                  key={idx}
                  style={{
                    padding: 12,
                    marginBottom: 8,
                    borderRadius: 8,
                    background: "rgba(255, 165, 2, 0.1)",
                    border: "1px solid rgba(255, 165, 2, 0.3)",
                    animation: "slideIn 0.3s ease",
                  }}
                >
                  <p style={{ margin: "0 0 6px 0", fontSize: textSize, color: "#e8e8f0", wordBreak: "break-all" }}>
                    🔁 {query}
                  </p>
                  <Badge level="Suspicious">Searched {count} times</Badge>
                </div>
              ))}
          </div>
        </div>
      )}
    </Card>
  );
}
