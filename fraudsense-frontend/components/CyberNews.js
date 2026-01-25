"use client";

import { useState, useEffect } from "react";
import Card from "./Card";

export default function CyberNews() {
  const [news, setNews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [language, setLanguage] = useState("en");
  const [expandedId, setExpandedId] = useState(null);

  const translations = {
    en: {
      title: "Cyber Fraud News",
      subtitle: "Latest cyber fraud alerts and security updates",
      loading: "Loading news...",
      error: "Failed to load news",
      noNews: "No news available",
      readMore: "Read More",
      readLess: "Read Less",
      updated: "Updated",
      source: "Source",
    },
    hi: {
      title: "साइबर धोखाधड़ी समाचार",
      subtitle: "नवीनतम साइबर धोखाधड़ी सतर्कता और सुरक्षा अपडेट",
      loading: "समाचार लोड हो रहे हैं...",
      error: "समाचार लोड करने में विफल",
      noNews: "कोई समाचार उपलब्ध नहीं",
      readMore: "और पढ़ें",
      readLess: "कम पढ़ें",
      updated: "अपडेट किया गया",
      source: "स्रोत",
    },
  };

  const t = translations[language];

  useEffect(() => {
    const fetchNews = async () => {
      try {
        setLoading(true);
        const response = await fetch(
          `https://newsdata.io/api/1/news?q=cyber%20fraud%20OR%20cybersecurity%20OR%20scam&language=${language}&apikey=pub_db522995b4bf4e7185b9cb12914641d9`
        );
        const data = await response.json();
        
        if (data.results) {
          setNews(data.results.slice(0, 10));
        }
        setError(null);
      } catch (err) {
        console.error("Error fetching news:", err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchNews();
    
    // Refresh news every 10 minutes
    const interval = setInterval(fetchNews, 10 * 60 * 1000);
    return () => clearInterval(interval);
  }, [language]);

  const handleLanguageChange = (lang) => {
    setLanguage(lang);
    setExpandedId(null);
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString(language === "hi" ? "hi-IN" : "en-US", {
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  return (
    <div style={{ marginBottom: 24 }}>
      <div style={{ marginBottom: 16 }}>
        <h3 style={{ margin: "0 0 8px 0", color: "#f0f0f8" }}>📰 {t.title}</h3>
        <p style={{ margin: "0 0 12px 0", fontSize: 13, color: "var(--muted)" }}>
          {t.subtitle}
        </p>

        {/* Language Selector */}
        <div style={{ display: "flex", gap: 8, marginBottom: 12 }}>
          <button
            onClick={() => handleLanguageChange("en")}
            style={{
              padding: "6px 12px",
              borderRadius: 6,
              border: "1px solid",
              borderColor: language === "en" ? "var(--accent-blue)" : "var(--border)",
              background: language === "en" ? "rgba(0, 212, 255, 0.1)" : "transparent",
              color: language === "en" ? "var(--accent-blue)" : "var(--muted)",
              cursor: "pointer",
              fontSize: "12px",
              fontWeight: 500,
              transition: "all 0.3s ease",
            }}
          >
            English
          </button>
          <button
            onClick={() => handleLanguageChange("hi")}
            style={{
              padding: "6px 12px",
              borderRadius: 6,
              border: "1px solid",
              borderColor: language === "hi" ? "var(--orange)" : "var(--border)",
              background: language === "hi" ? "rgba(255, 140, 0, 0.1)" : "transparent",
              color: language === "hi" ? "var(--orange)" : "var(--muted)",
              cursor: "pointer",
              fontSize: "12px",
              fontWeight: 500,
              transition: "all 0.3s ease",
            }}
          >
            हिंदी
          </button>
        </div>
      </div>

      {/* News List */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(300px, 1fr))", gap: 12 }}>
        {loading ? (
          <Card style={{ gridColumn: "1 / -1", textAlign: "center", padding: 24 }}>
            <p style={{ color: "var(--muted)" }}>{t.loading}</p>
          </Card>
        ) : error ? (
          <Card style={{ gridColumn: "1 / -1", textAlign: "center", padding: 24 }}>
            <p style={{ color: "var(--error)" }}>⚠️ {t.error}</p>
          </Card>
        ) : news.length === 0 ? (
          <Card style={{ gridColumn: "1 / -1", textAlign: "center", padding: 24 }}>
            <p style={{ color: "var(--muted)" }}>{t.noNews}</p>
          </Card>
        ) : (
          news.map((article, index) => (
            <Card
              key={index}
              style={{
                display: "flex",
                flexDirection: "column",
                cursor: "pointer",
                transition: "all 0.3s ease",
                border: "1px solid var(--border)",
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.borderColor = "var(--accent-blue)";
                e.currentTarget.style.boxShadow = "0 4px 12px rgba(0, 212, 255, 0.2)";
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.borderColor = "var(--border)";
                e.currentTarget.style.boxShadow = "none";
              }}
            >
              {/* Image */}
              {article.image_url && (
                <img
                  src={article.image_url}
                  alt={article.title}
                  style={{
                    width: "100%",
                    height: 180,
                    objectFit: "cover",
                    borderRadius: "8px 8px 0 0",
                    marginBottom: 12,
                  }}
                  onError={(e) => {
                    e.target.style.display = "none";
                  }}
                />
              )}

              {/* Title */}
              <h4
                style={{
                  margin: "0 0 8px 0",
                  fontSize: 14,
                  fontWeight: 600,
                  color: "#f0f0f8",
                  lineHeight: 1.4,
                }}
              >
                {article.title}
              </h4>

              {/* Description */}
              <p
                style={{
                  margin: "0 0 12px 0",
                  fontSize: 12,
                  color: "var(--muted)",
                  lineHeight: 1.5,
                  flex: 1,
                }}
              >
                {expandedId === index
                  ? article.description || article.content || "No description available"
                  : (article.description || article.content || "No description available").substring(0, 100) + "..."}
              </p>

              {/* Metadata */}
              <div style={{ fontSize: 11, color: "var(--muted)", marginBottom: 12 }}>
                <p style={{ margin: "0 0 4px 0" }}>
                  📅 {t.updated}: {formatDate(article.pubDate)}
                </p>
                {article.source_id && (
                  <p style={{ margin: 0 }}>
                    {t.source}: {article.source_id}
                  </p>
                )}
              </div>

              {/* Actions */}
              <div style={{ display: "flex", gap: 8 }}>
                <button
                  onClick={() => setExpandedId(expandedId === index ? null : index)}
                  style={{
                    flex: 1,
                    padding: "8px 12px",
                    borderRadius: 6,
                    border: "1px solid var(--accent-blue)",
                    background: "rgba(0, 212, 255, 0.1)",
                    color: "var(--accent-blue)",
                    cursor: "pointer",
                    fontSize: "11px",
                    fontWeight: 500,
                    transition: "all 0.3s ease",
                  }}
                  onMouseEnter={(e) => {
                    e.target.style.background = "rgba(0, 212, 255, 0.2)";
                  }}
                  onMouseLeave={(e) => {
                    e.target.style.background = "rgba(0, 212, 255, 0.1)";
                  }}
                >
                  {expandedId === index ? t.readLess : t.readMore}
                </button>
                {article.link && (
                  <a
                    href={article.link}
                    target="_blank"
                    rel="noopener noreferrer"
                    style={{
                      flex: 1,
                      padding: "8px 12px",
                      borderRadius: 6,
                      border: "1px solid var(--orange)",
                      background: "rgba(255, 140, 0, 0.1)",
                      color: "var(--orange)",
                      cursor: "pointer",
                      fontSize: "11px",
                      fontWeight: 500,
                      textDecoration: "none",
                      textAlign: "center",
                      transition: "all 0.3s ease",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                    }}
                    onMouseEnter={(e) => {
                      e.target.style.background = "rgba(255, 140, 0, 0.2)";
                    }}
                    onMouseLeave={(e) => {
                      e.target.style.background = "rgba(255, 140, 0, 0.1)";
                    }}
                  >
                    🔗 Visit
                  </a>
                )}
              </div>
            </Card>
          ))
        )}
      </div>
    </div>
  );
}
