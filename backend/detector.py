"""
Fraud detection logic and rules
"""
from typing import List, Tuple
import re


class FraudDetector:
    """Enhanced rule-based fraud detection engine with improved accuracy"""
    
    URGENCY_WORDS = {
        "urgent", "immediately", "act now", "quickly", "hurry", "asap", "right now",
        "expire", "expires", "expiring", "deadline", "limited time", "last chance",
        "within 24 hours", "today only", "final notice", "time sensitive"
    }
    
    REWARD_WORDS = {
        "won", "prize", "reward", "claim", "lottery", "jackpot", "winner", "congratulations",
        "selected", "chosen", "lucky", "free gift", "cash prize", "million", "thousand",
        "inheritance", "beneficiary", "compensation", "refund"
    }
    
    BANKING_WORDS = {
        "otp", "bank", "account", "verify", "confirm", "password", "pin", "cvv",
        "card number", "debit card", "credit card", "netbanking", "mobile banking",
        "kyc", "aadhar", "pan", "suspended", "blocked", "frozen", "unauthorized",
        "transaction", "payment", "transfer", "atm"
    }
    
    LINK_INDICATORS = {
        "http", "www", "click", "link", "url", "website", "portal", "login",
        "bit.ly", "tinyurl", "short.link", "download", "install", "update"
    }
    
    SCAM_PATTERNS = {
        "government", "income tax", "customs", "police", "court", "legal action",
        "arrest warrant", "case filed", "investigation", "fine", "penalty",
        "emi", "loan", "credit", "debt", "collection", "recovery"
    }
    
    EMOTIONAL_MANIPULATION = {
        "help", "emergency", "accident", "hospital", "medical", "surgery",
        "family", "relative", "friend", "trouble", "problem", "crisis"
    }
    
    # Cryptocurrency scam keywords
    CRYPTO_KEYWORDS = {
        "bitcoin", "ethereum", "crypto", "blockchain", "wallet", "mining",
        "trading", "exchange", "coin", "token", "nft", "defi", "smart contract",
        "hodl", "moon", "lambo", "pump", "dump", "rug pull", "airdrop",
        "presale", "ico", "altcoin", "shitcoin", "memecoin", "satoshi"
    }
    
    CRYPTO_MONEY_WORDS = {
        "invest", "profit", "return", "double", "triple", "guaranteed",
        "passive income", "easy money", "quick cash", "wealth", "rich",
        "financial freedom", "retire", "passive", "yield", "stake"
    }
    
    # Romance scam keywords
    ROMANCE_KEYWORDS = {
        "love", "sweetheart", "darling", "honey", "baby", "dear", "miss you",
        "lonely", "relationship", "marriage", "dating", "soulmate", "forever",
        "trust", "believe", "special", "beautiful", "handsome", "perfect",
        "destiny", "fate", "meant to be", "true love", "heart"
    }
    
    ROMANCE_MONEY_WORDS = {
        "money", "send", "transfer", "payment", "urgent", "emergency",
        "help", "need", "problem", "trouble", "hospital", "medical",
        "business", "investment", "visa", "ticket", "travel", "visa fee"
    }
    
    # Job offer scam keywords
    JOB_KEYWORDS = {
        "job", "employment", "hiring", "position", "vacancy", "recruit",
        "work from home", "remote", "freelance", "part-time", "full-time",
        "salary", "wage", "compensation", "benefits", "interview", "apply"
    }
    
    JOB_SCAM_WORDS = {
        "upfront", "fee", "payment", "deposit", "advance", "processing",
        "training", "kit", "equipment", "software", "license", "certification",
        "guarantee", "easy money", "quick cash", "no experience", "no skills"
    }
    
    # Investment fraud keywords
    INVESTMENT_KEYWORDS = {
        "invest", "investment", "stock", "fund", "portfolio", "trading",
        "forex", "crypto", "commodity", "bond", "mutual fund", "etf",
        "broker", "advisor", "financial", "market", "return", "profit"
    }
    
    INVESTMENT_FRAUD_WORDS = {
        "guaranteed", "guaranteed return", "double", "triple", "risk-free",
        "sure profit", "can't lose", "exclusive", "limited opportunity",
        "act now", "hurry", "deadline", "minimum investment", "upfront"
    }
    
    @classmethod
    def detect_crypto_scam(cls, text_lower: str) -> Tuple[int, str]:
        """
        Detect cryptocurrency scam patterns.
        Returns: (score, reason)
        """
        crypto_matches = sum(1 for word in cls.CRYPTO_KEYWORDS if word in text_lower)
        money_matches = sum(1 for word in cls.CRYPTO_MONEY_WORDS if word in text_lower)
        
        if crypto_matches > 0 and money_matches > 0:
            # Both crypto keywords and money-related words present
            score = min((crypto_matches + money_matches) * 12, 40)
            return score, f"Cryptocurrency scam pattern detected ({crypto_matches} crypto + {money_matches} money indicators)"
        elif crypto_matches >= 2:
            # Multiple crypto keywords alone
            score = min(crypto_matches * 8, 25)
            return score, f"Cryptocurrency-related content detected ({crypto_matches} indicators)"
        
        return 0, ""
    
    @classmethod
    def detect_romance_scam(cls, text_lower: str) -> Tuple[int, str]:
        """
        Detect romance scam patterns with emotional manipulation.
        Returns: (score, reason)
        """
        romance_matches = sum(1 for word in cls.ROMANCE_KEYWORDS if word in text_lower)
        money_matches = sum(1 for word in cls.ROMANCE_MONEY_WORDS if word in text_lower)
        
        if romance_matches > 0 and money_matches > 0:
            # Emotional language combined with money request
            score = min((romance_matches + money_matches) * 14, 45)
            return score, f"Romance scam pattern detected ({romance_matches} emotional + {money_matches} money indicators)"
        elif romance_matches >= 3:
            # Multiple emotional manipulation keywords
            score = min(romance_matches * 7, 20)
            return score, f"Emotional manipulation tactics detected ({romance_matches} indicators)"
        
        return 0, ""
    
    @classmethod
    def detect_job_scam(cls, text_lower: str) -> Tuple[int, str]:
        """
        Detect job offer scam patterns.
        Returns: (score, reason)
        """
        job_matches = sum(1 for word in cls.JOB_KEYWORDS if word in text_lower)
        scam_matches = sum(1 for word in cls.JOB_SCAM_WORDS if word in text_lower)
        
        if job_matches > 0 and scam_matches > 0:
            # Job-related content with upfront payment/fee indicators
            score = min((job_matches + scam_matches) * 13, 42)
            return score, f"Job offer scam pattern detected ({job_matches} job + {scam_matches} fee indicators)"
        elif job_matches >= 2 and scam_matches >= 1:
            # Job posting with suspicious fee language
            score = min((job_matches + scam_matches) * 11, 35)
            return score, f"Suspicious job offer detected ({job_matches} job + {scam_matches} fee indicators)"
        
        return 0, ""
    
    @classmethod
    def detect_investment_fraud(cls, text_lower: str) -> Tuple[int, str]:
        """
        Detect investment fraud and Ponzi scheme patterns.
        Returns: (score, reason)
        """
        investment_matches = sum(1 for word in cls.INVESTMENT_KEYWORDS if word in text_lower)
        fraud_matches = sum(1 for word in cls.INVESTMENT_FRAUD_WORDS if word in text_lower)
        
        if investment_matches > 0 and fraud_matches > 0:
            # Investment language with guaranteed return/risk-free claims
            score = min((investment_matches + fraud_matches) * 15, 48)
            return score, f"Investment fraud pattern detected ({investment_matches} investment + {fraud_matches} fraud indicators)"
        elif investment_matches >= 2 and fraud_matches >= 2:
            # Multiple investment and fraud indicators
            score = min((investment_matches + fraud_matches) * 12, 40)
            return score, f"Suspicious investment scheme detected ({investment_matches} investment + {fraud_matches} fraud indicators)"
        
        return 0, ""
    
    @classmethod
    def analyze(cls, text: str) -> Tuple[int, str, List[str]]:
        """
        Analyze text for fraud indicators with enhanced accuracy.
        Returns: (score, risk_level, reasons)
        """
        text_lower = text.lower()
        score = 0
        reasons: List[str] = []
        
        # Rule 1: Urgency-based language (High weight)
        urgency_matches = sum(1 for word in cls.URGENCY_WORDS if word in text_lower)
        if urgency_matches > 0:
            urgency_score = min(urgency_matches * 15, 30)  # Cap at 30
            score += urgency_score
            reasons.append(f"Urgency language detected ({urgency_matches} indicators)")
        
        # Rule 2: Fake reward / lottery (Very High weight)
        reward_matches = sum(1 for word in cls.REWARD_WORDS if word in text_lower)
        if reward_matches > 0:
            reward_score = min(reward_matches * 20, 35)  # Cap at 35
            score += reward_score
            reasons.append(f"Reward/lottery scam pattern ({reward_matches} indicators)")
        
        # Rule 3: Banking / OTP / Financial scam (High weight)
        banking_matches = sum(1 for word in cls.BANKING_WORDS if word in text_lower)
        if banking_matches > 0:
            banking_score = min(banking_matches * 18, 32)  # Cap at 32
            score += banking_score
            reasons.append(f"Financial/banking scam indicators ({banking_matches} found)")
        
        # Rule 4: Suspicious links (Medium weight)
        link_matches = sum(1 for indicator in cls.LINK_INDICATORS if indicator in text_lower)
        if link_matches > 0:
            link_score = min(link_matches * 12, 20)  # Cap at 20
            score += link_score
            reasons.append(f"Suspicious link patterns ({link_matches} indicators)")
        
        # Rule 5: Government/Authority impersonation (High weight)
        scam_matches = sum(1 for word in cls.SCAM_PATTERNS if word in text_lower)
        if scam_matches > 0:
            scam_score = min(scam_matches * 16, 28)  # Cap at 28
            score += scam_score
            reasons.append(f"Authority impersonation detected ({scam_matches} indicators)")
        
        # Rule 6: Emotional manipulation (Medium weight)
        emotion_matches = sum(1 for word in cls.EMOTIONAL_MANIPULATION if word in text_lower)
        if emotion_matches > 0:
            emotion_score = min(emotion_matches * 10, 18)  # Cap at 18
            score += emotion_score
            reasons.append(f"Emotional manipulation tactics ({emotion_matches} indicators)")
        
        # Rule 7: Cryptocurrency scam detection (High weight)
        crypto_score, crypto_reason = cls.detect_crypto_scam(text_lower)
        if crypto_score > 0:
            score += crypto_score
            reasons.append(crypto_reason)
        
        # Rule 8: Romance scam detection (High weight)
        romance_score, romance_reason = cls.detect_romance_scam(text_lower)
        if romance_score > 0:
            score += romance_score
            reasons.append(romance_reason)
        
        # Rule 9: Job offer scam detection (High weight)
        job_score, job_reason = cls.detect_job_scam(text_lower)
        if job_score > 0:
            score += job_score
            reasons.append(job_reason)
        
        # Rule 10: Investment fraud detection (High weight)
        investment_score, investment_reason = cls.detect_investment_fraud(text_lower)
        if investment_score > 0:
            score += investment_score
            reasons.append(investment_reason)
        
        # Rule 11: Phone number patterns (High weight for suspicious patterns)
        phone_pattern = re.search(r'[\+]?[0-9\s\-\(\)]{10,}', text)
        if phone_pattern:
            phone = phone_pattern.group()
            # Check for suspicious patterns
            digits_only = re.sub(r'[^\d]', '', phone)
            if len(digits_only) >= 10:
                # Sequential numbers
                if re.search(r'0123|1234|2345|3456|4567|5678|6789|7890|9876|8765|7654|6543|5432|4321', digits_only):
                    score += 25
                    reasons.append("Suspicious sequential phone number pattern")
                # Repeated digits
                elif re.search(r'(\d)\1{4,}', digits_only):
                    score += 20
                    reasons.append("Suspicious repeated digits in phone number")
        
        # Rule 12: Email patterns (Medium weight)
        email_pattern = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text_lower)
        if email_pattern:
            email = email_pattern.group()
            # Check for suspicious domains
            suspicious_domains = ['secure', 'verify', 'update', 'confirm', 'bank', 'official']
            if any(domain in email for domain in suspicious_domains):
                score += 15
                reasons.append("Suspicious email domain pattern")
        
        # Rule 13: URL patterns (High weight for suspicious URLs)
        url_pattern = re.search(r'https?://[^\s]+|www\.[^\s]+', text_lower)
        if url_pattern:
            url = url_pattern.group()
            # Check for suspicious URL patterns
            if any(pattern in url for pattern in ['bit.ly', 'tinyurl', 'short', 'secure', 'verify']):
                score += 22
                reasons.append("Suspicious URL shortener or phishing pattern")
        
        # Rule 14: Multiple contact methods (Medium weight)
        contact_methods = 0
        if re.search(r'[\+]?[0-9\s\-\(\)]{10,}', text):
            contact_methods += 1
        if re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text):
            contact_methods += 1
        if re.search(r'https?://[^\s]+|www\.[^\s]+', text):
            contact_methods += 1
        
        if contact_methods >= 2:
            score += 12
            reasons.append(f"Multiple contact methods provided ({contact_methods} found)")
        
        # Normalize score (cap at 100)
        if score > 100:
            score = 100
        
        # Determine risk level with more nuanced thresholds
        if score <= 25:
            level = "Safe"
        elif score <= 55:
            level = "Suspicious"
        else:
            level = "High Risk"
        
        # Add confidence indicator
        if not reasons:
            reasons.append("No fraud indicators detected")
        
        return score, level, reasons
