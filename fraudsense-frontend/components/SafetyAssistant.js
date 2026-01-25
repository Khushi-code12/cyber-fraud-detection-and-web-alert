import { useState } from "react";
import Button from "./Button";
import Card from "./Card";
import Alert from "./Alert";

export default function SafetyAssistant({ elderMode = false, language = "en" }) {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [userInput, setUserInput] = useState("");
  const [currentLanguage, setCurrentLanguage] = useState(language);

  const translations = {
    en: {
      title: "Safety Guardian",
      placeholder: "Ask me anything about fraud prevention...",
      greeting: "Hello! 👋 I'm your Safety Guardian",
      greetingSub: "I'm here to help you stay safe from fraud. Just ask me about:",
      examples: "Unknown calls • OTP protection • Suspicious links • Money requests • Email safety • Password security",
      sendBtn: "Send",
      quickTips: "Quick Tips",
      askMe: "Ask me about:",
      unknown_call: {
        title: "Protection from Unknown Calls 📞",
        steps: [
          "🛑 Never share OTP or personal information over calls",
          "☎️ Always hang up and call your bank directly from official number",
          "📱 Verify requests using official app or website",
          "⚠️ Report suspicious calls to your bank and cybercrime portal",
          "🚨 Report to Cyber Cell: 1930 (India) or contact local cybercrime unit",
          "💡 Tip: Legitimate banks never call asking for OTP or passwords",
        ],
      },
      otp: {
        title: "OTP Security - Keep It Private! 🔐",
        steps: [
          "⛔ NEVER, EVER share your OTP with anyone",
          "🏦 Remember: Your bank will never ask for OTP via call or SMS",
          "🔒 OTP is like your personal PIN - keep it to yourself always",
          "📞 If someone asks for OTP, it's a SCAM - hang up immediately",
          "🚨 Report to your bank immediately and contact Cyber Cell: 1930",
          "💡 Tip: Change your passwords after reporting an OTP leak",
        ],
      },
      link: {
        title: "Stay Safe from Suspicious Links 🔗",
        steps: [
          "❌ Don't click links from unknown people or suspicious messages",
          "👀 Always check the URL carefully - look for typos like 'amazno.com' instead of 'amazon.com'",
          "🔍 Hover over links to see where they actually lead",
          "📲 Instead of clicking, visit official websites directly",
          "⚠️ Phishing links look real but steal your information",
          "🚨 Report phishing to Cyber Cell: 1930 or cybercrime.gov.in",
        ],
      },
      money: {
        title: "Money Request Safety Guide 💰",
        steps: [
          "🚫 Always verify the caller through a known contact method",
          "🏦 Call the official number, never use the number they provided",
          "⏸️ Don't rush - real emergencies can wait 5 minutes for verification",
          "👨‍👩‍👧 Always confirm with family members before sending money",
          "🔔 Scammers create fake urgency - take time to verify",
          "🚨 If scammed, report immediately to Cyber Cell: 1930 and your bank",
        ],
      },
      email: {
        title: "Email Safety - Protect Your Account 📧",
        steps: [
          "✉️ Always check sender email address carefully - scammers use fake addresses",
          "🔗 Don't click links in emails - go directly to the website",
          "👤 Banks and PayPal NEVER ask for passwords via email",
          "📎 Be careful with email attachments - they may contain malware",
          "🚫 If something feels wrong, it probably is - trust your instinct",
          "🚨 Report phishing emails to Cyber Cell: 1930 or cybercrime.gov.in",
        ],
      },
      password: {
        title: "Password Security Best Practices 🔑",
        steps: [
          "🔐 Use strong passwords: at least 12 characters with mix of letters, numbers, symbols",
          "🚫 Never share your password with anyone, not even bank staff",
          "🔄 Change passwords regularly, especially after any suspicious activity",
          "❌ Don't use same password for multiple accounts",
          "📱 Enable 2FA (Two-Factor Authentication) whenever available",
          "🚨 If compromised, change all passwords and contact Cyber Cell: 1930",
        ],
      },
      general: {
        title: "General Fraud Prevention Tips 🛡️",
        steps: [
          "📱 Be cautious with contacts you don't know - verify before sharing info",
          "🔐 Protect your OTP, passwords, and PIN codes with your life",
          "🔍 Always verify requests before taking action",
          "⚠️ Report suspicious activity to authorities and your bank immediately",
          "📲 Install security updates on your phone and computer",
          "🚨 Emergency: Contact Cyber Cell at 1930 (India) or local cybercrime unit",
        ],
      },
    },
    hi: {
      title: "सुरक्षा संरक्षक",
      placeholder: "धोखाधड़ी से बचाव के बारे में कुछ भी पूछें...",
      greeting: "नमस्ते! 👋 मैं आपका सुरक्षा संरक्षक हूं",
      greetingSub: "मैं आपको धोखाधड़ी से सुरक्षित रहने में मदद करने के लिए यहां हूं। बस मुझसे पूछें:",
      examples: "अपरिचित कॉल • OTP सुरक्षा • संदिग्ध लिंक • पैसे के अनुरोध • ईमेल सुरक्षा • पासवर्ड सुरक्षा",
      sendBtn: "भेजें",
      quickTips: "त्वरित सुझाव",
      askMe: "मुझसे पूछें:",
      unknown_call: {
        title: "अपरिचित कॉल से सुरक्षा 📞",
        steps: [
          "🛑 कभी भी फोन पर OTP या व्यक्तिगत जानकारी साझा न करें",
          "☎️ हमेशा कॉल काटें और अपने बैंक को सीधे आधिकारिक नंबर से कॉल करें",
          "📱 आधिकारिक ऐप या वेबसाइट का उपयोग करके अनुरोध को सत्यापित करें",
          "⚠️ संदिग्ध कॉल को अपने बैंक और साइबर क्राइम पोर्टल को रिपोर्ट करें",
          "🚨 साइबर सेल को रिपोर्ट करें: 1930 (भारत) या स्थानीय साइबर क्राइम यूनिट",
          "💡 याद रखें: असली बैंक कभी OTP या पासवर्ड के लिए कॉल नहीं करते",
        ],
      },
      otp: {
        title: "OTP सुरक्षा - इसे निजी रखें! 🔐",
        steps: [
          "⛔ कभी भी अपना OTP किसी के साथ साझा न करें",
          "🏦 याद रखें: आपका बैंक कभी भी कॉल या SMS के माध्यम से OTP नहीं मांगेगा",
          "🔒 OTP आपका व्यक्तिगत PIN है - इसे हमेशा अपने पास रखें",
          "📞 अगर कोई OTP मांगे तो यह एक धोखा है - तुरंत कॉल काटें",
          "🚨 तुरंत अपने बैंक को रिपोर्ट करें और साइबर सेल को कॉल करें: 1930",
          "💡 युक्ति: OTP लीक होने के बाद अपने पासवर्ड बदलें",
        ],
      },
      link: {
        title: "संदिग्ध लिंक से सुरक्षित रहें 🔗",
        steps: [
          "❌ अज्ञात लोगों या संदिग्ध संदेशों से लिंक पर क्लिक न करें",
          "👀 हमेशा URL को सावधानी से देखें - 'amazon.com' की जगह 'amazno.com' जैसी गलतियों को देखें",
          "🔍 लिंक पर होवर करके देखें कि वह वास्तव में कहाँ जाता है",
          "📲 क्लिक करने के बजाय, सीधे आधिकारिक वेबसाइट पर जाएं",
          "⚠️ फिशिंग लिंक असली दिखते हैं लेकिन आपकी जानकारी चोरी करते हैं",
          "🚨 फिशिंग को साइबर सेल को रिपोर्ट करें: 1930 या cybercrime.gov.in",
        ],
      },
      money: {
        title: "पैसे के अनुरोध सुरक्षा मार्गदर्शन 💰",
        steps: [
          "🚫 हमेशा ज्ञात संपर्क विधि से कॉलर को सत्यापित करें",
          "🏦 आधिकारिक नंबर पर कॉल करें, कभी भी वह नंबर न दिया गया नंबर",
          "⏸️ जल्दबाजी न करें - असली आपात स्थितियां सत्यापन के लिए 5 मिनट प्रतीक्षा कर सकती हैं",
          "👨‍👩‍👧 पैसे भेजने से पहले हमेशा परिवार के सदस्यों से पुष्टि करें",
          "🔔 धोखेबाज नकली जरूरिता बनाते हैं - सत्यापन के लिए समय लें",
          "🚨 धोखे का शिकार हुए तो तुरंत साइबर सेल को कॉल करें: 1930 और अपने बैंक को",
        ],
      },
      email: {
        title: "ईमेल सुरक्षा - अपना खाता सुरक्षित रखें 📧",
        steps: [
          "✉️ हमेशा प्रेषक के ईमेल पते को सावधानी से देखें - धोखेबाज नकली पते का उपयोग करते हैं",
          "🔗 ईमेल में लिंक पर क्लिक न करें - सीधे वेबसाइट पर जाएं",
          "👤 बैंक और पेपल कभी भी ईमेल के माध्यम से पासवर्ड नहीं मांगते",
          "📎 ईमेल अनुलग्नकों के साथ सावधानी रखें - इनमें मैलवेयर हो सकता है",
          "🚫 अगर कुछ गलत लगे तो वह शायद है - अपने अंतर्ज्ञान पर विश्वास करें",
          "🚨 फिशिंग ईमेल को साइबर सेल को रिपोर्ट करें: 1930 या cybercrime.gov.in",
        ],
      },
      password: {
        title: "पासवर्ड सुरक्षा सर्वोत्तम प्रथाएं 🔑",
        steps: [
          "🔐 मजबूत पासवर्ड का उपयोग करें: कम से कम 12 वर्ण, अक्षर, संख्या, प्रतीकों का मिश्रण",
          "🚫 अपना पासवर्ड किसी के साथ साझा न करें, बैंक स्टाफ के साथ भी नहीं",
          "🔄 नियमित रूप से पासवर्ड बदलें, विशेषकर किसी संदिग्ध गतिविधि के बाद",
          "❌ एक ही पासवर्ड कई खातों के लिए न बनाएं",
          "📱 जहां संभव हो 2FA (Two-Factor Authentication) सक्षम करें",
          "🚨 समझौता होने पर सभी पासवर्ड बदलें और साइबर सेल को कॉल करें: 1930",
        ],
      },
      general: {
        title: "सामान्य धोखाधड़ी रोकथाम सुझाव 🛡️",
        steps: [
          "📱 उन संपर्कों के साथ सावधानी रखें जिन्हें आप नहीं जानते - सूचना साझा करने से पहले सत्यापित करें",
          "🔐 अपने OTP, पासवर्ड और PIN कोड को अपनी जान की तरह सुरक्षित रखें",
          "🔍 कार्रवाई करने से पहले हमेशा अनुरोधों को सत्यापित करें",
          "⚠️ संदिग्ध गतिविधि को तुरंत अधिकारियों और अपने बैंक को रिपोर्ट करें",
          "📲 अपने फोन और कंप्यूटर पर सुरक्षा अपडेट स्थापित करें",
          "🚨 आपातकाल: साइबर सेल को कॉल करें 1930 (भारत) या स्थानीय साइबर क्राइम यूनिट",
        ],
      },
    },
  };

  const handleSendMessage = () => {
    if (!userInput.trim()) return;

    const userMsg = { type: "user", text: userInput };
    setMessages([...messages, userMsg]);

    // Find matching tip
    const input = userInput.toLowerCase();
    const tipsDb = translations[currentLanguage];
    let response = null;

    const keywords = {
      unknown_call: ["call", "caller", "कॉल", "कॉलर", "अपरिचित", "phone", "फोन"],
      otp: ["otp", "वन टाइम", "one time", "password", "पासवर्ड"],
      link: ["link", "click", "url", "लिंक", "क्लिक", "website", "वेबसाइट"],
      money: ["money", "send", "transfer", "पैसा", "भेजें", "transfer", "payment", "भुगतान"],
      email: ["email", "mail", "ईमेल", "मेल", "message", "संदेश"],
      password: ["password", "pwd", "पासवर्ड", "secure", "सुरक्षित"],
    };

    for (const [key, words] of Object.entries(keywords)) {
      if (words.some(word => input.includes(word))) {
        response = tipsDb[key];
        break;
      }
    }

    if (!response) {
      response = tipsDb.general;
    }

    setTimeout(() => {
      const assistantMsg = {
        type: "assistant",
        title: response.title,
        steps: response.steps,
      };
      setMessages((prev) => [...prev, assistantMsg]);
    }, 500);

    setUserInput("");
  };

  const textSize = elderMode ? "16px" : "14px";
  const lineHeight = elderMode ? "1.8" : "1.5";
  const t = translations[currentLanguage];

  return (
    <>
      {/* Floating Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        style={{
          position: "fixed",
          bottom: 24,
          right: 24,
          width: 60,
          height: 60,
          borderRadius: "50%",
          background: "linear-gradient(135deg, var(--accent-blue), var(--orange))",
          border: "none",
          color: "#fff",
          fontSize: elderMode ? "28px" : "24px",
          cursor: "pointer",
          boxShadow: "0 4px 12px rgba(0, 212, 255, 0.4)",
          transition: "all 0.3s ease",
          zIndex: 1000,
        }}
        onMouseEnter={(e) => (e.target.style.transform = "scale(1.1)")}
        onMouseLeave={(e) => (e.target.style.transform = "scale(1)")}
        title={t.title}
      >
        🤖
      </button>

      {/* Chat Window */}
      {isOpen && (
        <div
          style={{
            position: "fixed",
            bottom: 100,
            right: 24,
            width: elderMode ? 450 : 380,
            maxHeight: 600,
            background: "var(--bg-dark)",
            borderRadius: 12,
            boxShadow: "0 8px 32px rgba(0, 0, 0, 0.3)",
            display: "flex",
            flexDirection: "column",
            border: "1px solid var(--border)",
            zIndex: 1000,
            animation: "slideIn 0.3s ease",
          }}
        >
          {/* Header */}
          <div
            style={{
              padding: 16,
              borderBottom: "1px solid var(--border)",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              background: "linear-gradient(135deg, var(--accent-blue), var(--orange))",
              borderRadius: "12px 12px 0 0",
            }}
          >
            <div style={{ color: "#fff", fontWeight: 700, fontSize: elderMode ? "16px" : "14px" }}>
              🛡️ {t.title}
            </div>
            <button
              onClick={() => setIsOpen(false)}
              style={{
                background: "none",
                border: "none",
                color: "#fff",
                fontSize: "20px",
                cursor: "pointer",
              }}
            >
              ✕
            </button>
          </div>

          {/* Language Selector */}
          <div
            style={{
              padding: "8px 16px",
              borderBottom: "1px solid var(--border)",
              display: "flex",
              gap: 8,
              alignItems: "center",
            }}
          >
            <span style={{ fontSize: "12px", color: "#ffffff" }}>Language:</span>
            <button
              onClick={() => setCurrentLanguage("en")}
              style={{
                padding: "4px 10px",
                borderRadius: 4,
                border: "1px solid",
                borderColor: currentLanguage === "en" ? "var(--accent-blue)" : "var(--border)",
                background: currentLanguage === "en" ? "rgba(0, 212, 255, 0.1)" : "transparent",
                color: currentLanguage === "en" ? "var(--accent-blue)" : "var(--muted)",
                cursor: "pointer",
                fontSize: "11px",
                fontWeight: 500,
              }}
            >
              English
            </button>
            <button
              onClick={() => setCurrentLanguage("hi")}
              style={{
                padding: "4px 10px",
                borderRadius: 4,
                border: "1px solid",
                borderColor: currentLanguage === "hi" ? "var(--orange)" : "var(--border)",
                background: currentLanguage === "hi" ? "rgba(255, 140, 0, 0.1)" : "transparent",
                color: currentLanguage === "hi" ? "var(--orange)" : "var(--muted)",
                cursor: "pointer",
                fontSize: "11px",
                fontWeight: 500,
              }}
            >
              हिंदी
            </button>
          </div>

          {/* Messages */}
          <div
            style={{
              flex: 1,
              overflowY: "auto",
              padding: 16,
              display: "flex",
              flexDirection: "column",
              gap: 12,
              backgroundColor: "#000000",
            }}
          >
            {messages.length === 0 ? (
              <div
                style={{
                  textAlign: "center",
                  color: "#ffffff",
                  fontSize: elderMode ? "15px" : "13px",
                  lineHeight,
                }}
              >
                <div style={{ fontSize: elderMode ? "40px" : "32px", marginBottom: 12 }}>
                  👋
                </div>
                <p style={{ fontWeight: 600, color: "#e8e8f0", marginBottom: 8 }}>
                  {t.greeting}
                </p>
                <p style={{ marginBottom: 12 }}>{t.greetingSub}</p>
                <p style={{ fontSize: elderMode ? "14px" : "12px", marginBottom: 12 }}>
                  {t.examples}
                </p>
                <div style={{ fontSize: "11px", color: "#ffffff", marginTop: 12, paddingTop: 12, borderTop: "1px solid var(--border)" }}>
                  <p style={{ margin: "0 0 8px 0", fontWeight: 500 }}>💡 {t.quickTips}:</p>
                  <p style={{ margin: "4px 0" }}>• {t.askMe} "How to stay safe from phishing?"</p>
                  <p style={{ margin: "4px 0" }}>• "What should I do if I receive a suspicious call?"</p>
                  <p style={{ margin: "4px 0" }}>• "How to create a strong password?"</p>
                </div>
              </div>
            ) : (
              messages.map((msg, i) =>
                msg.type === "user" ? (
                  <div
                    key={i}
                    style={{
                      alignSelf: "flex-end",
                      background: "var(--accent-blue)",
                      color: "#fff",
                      padding: "12px 16px",
                      borderRadius: 12,
                      maxWidth: "85%",
                      fontSize: textSize,
                      lineHeight,
                      wordWrap: "break-word",
                      animation: "slideIn 0.3s ease",
                    }}
                  >
                    {msg.text}
                  </div>
                ) : (
                  <div
                    key={i}
                    style={{
                      alignSelf: "flex-start",
                      background: "rgba(0, 208, 132, 0.1)",
                      border: "1px solid var(--success)",
                      padding: 12,
                      borderRadius: 12,
                      maxWidth: "95%",
                      animation: "slideIn 0.3s ease",
                    }}
                  >
                    <div style={{ fontWeight: 700, marginBottom: 12, fontSize: textSize, color: "#ffffff" }}>
                      {msg.title}
                    </div>
                    {msg.steps.map((step, j) => (
                      <div
                        key={j}
                        style={{
                          fontSize: textSize,
                          color: "#ffffff",
                          marginBottom: j === msg.steps.length - 1 ? 0 : 8,
                          lineHeight: 1.6,
                        }}
                      >
                        {step}
                      </div>
                    ))}
                  </div>
                )
              )
            )}
          </div>

          {/* Input */}
          <div
            style={{
              padding: 12,
              borderTop: "1px solid var(--border)",
              display: "flex",
              gap: 8,
            }}
          >
            <input
              type="text"
              placeholder={t.placeholder}
              value={userInput}
              onChange={(e) => setUserInput(e.target.value)}
              onKeyPress={(e) => e.key === "Enter" && handleSendMessage()}
              style={{
                flex: 1,
                padding: "10px 12px",
                borderRadius: 6,
                border: "1px solid var(--border)",
                background: "var(--input-bg)",
                color: "#e8e8f0",
                fontSize: textSize,
              }}
            />
            <button
              onClick={handleSendMessage}
              style={{
                padding: "10px 14px",
                borderRadius: 6,
                background: "var(--accent-blue)",
                color: "#fff",
                border: "none",
                cursor: "pointer",
                fontSize: "16px",
                transition: "all 0.3s ease",
              }}
              onMouseEnter={(e) => (e.target.style.opacity = "0.8")}
              onMouseLeave={(e) => (e.target.style.opacity = "1")}
              title={t.sendBtn}
            >
              📤
            </button>
          </div>
        </div>
      )}
    </>
  );
}

