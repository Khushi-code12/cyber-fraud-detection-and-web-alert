#!/usr/bin/env python
"""
Test script to verify enhanced fraud detection rules
"""
from detector import FraudDetector


def test_crypto_scam():
    """Test cryptocurrency scam detection"""
    text = "Invest in Bitcoin now! Guaranteed 300% returns! Double your money!"
    score, level, reasons = FraudDetector.analyze(text)
    print(f"\n✓ Crypto Scam Test:")
    print(f"  Text: {text}")
    print(f"  Score: {score}, Level: {level}")
    print(f"  Reasons: {reasons}")
    assert score > 50, f"Expected high score for crypto scam, got {score}"
    assert level == "High Risk", f"Expected High Risk level, got {level}"
    assert any("Cryptocurrency" in r or "Investment" in r for r in reasons), "Expected crypto/investment reason"


def test_romance_scam():
    """Test romance scam detection"""
    text = "My darling, I love you so much. I need your help urgently. Please send me money for my medical emergency."
    score, level, reasons = FraudDetector.analyze(text)
    print(f"\n✓ Romance Scam Test:")
    print(f"  Text: {text}")
    print(f"  Score: {score}, Level: {level}")
    print(f"  Reasons: {reasons}")
    assert score > 30, f"Expected moderate score for romance scam, got {score}"
    assert any("Romance" in r or "Emotional" in r for r in reasons), "Expected romance/emotional reason"


def test_job_scam():
    """Test job offer scam detection"""
    text = "Work from home job! Easy money! Send $50 upfront fee for training kit and certification."
    score, level, reasons = FraudDetector.analyze(text)
    print(f"\n✓ Job Scam Test:")
    print(f"  Text: {text}")
    print(f"  Score: {score}, Level: {level}")
    print(f"  Reasons: {reasons}")
    assert score > 30, f"Expected moderate score for job scam, got {score}"
    assert any("Job" in r or "job" in r for r in reasons), "Expected job-related reason"


def test_investment_fraud():
    """Test investment fraud detection"""
    text = "Exclusive investment opportunity! Guaranteed returns! Risk-free! Limited time offer! Act now!"
    score, level, reasons = FraudDetector.analyze(text)
    print(f"\n✓ Investment Fraud Test:")
    print(f"  Text: {text}")
    print(f"  Score: {score}, Level: {level}")
    print(f"  Reasons: {reasons}")
    assert score > 40, f"Expected high score for investment fraud, got {score}"
    assert any("Investment" in r or "fraud" in r for r in reasons), "Expected investment/fraud reason"


def test_safe_message():
    """Test that safe messages are not flagged"""
    text = "Hello, how are you today? Let's meet for coffee tomorrow."
    score, level, reasons = FraudDetector.analyze(text)
    print(f"\n✓ Safe Message Test:")
    print(f"  Text: {text}")
    print(f"  Score: {score}, Level: {level}")
    print(f"  Reasons: {reasons}")
    assert score == 0, f"Expected score 0 for safe message, got {score}"
    assert level == "Safe", f"Expected Safe level, got {level}"


def test_combined_scams():
    """Test detection of combined scam patterns"""
    text = "My love, invest in Bitcoin now! Guaranteed 500% returns! Send money to my wallet immediately!"
    score, level, reasons = FraudDetector.analyze(text)
    print(f"\n✓ Combined Scams Test:")
    print(f"  Text: {text}")
    print(f"  Score: {score}, Level: {level}")
    print(f"  Reasons: {reasons}")
    assert score > 60, f"Expected very high score for combined scams, got {score}"
    assert level == "High Risk", f"Expected High Risk level, got {level}"


if __name__ == "__main__":
    print("=" * 70)
    print("Testing Enhanced Fraud Detection Rules")
    print("=" * 70)
    
    try:
        test_crypto_scam()
        test_romance_scam()
        test_job_scam()
        test_investment_fraud()
        test_safe_message()
        test_combined_scams()
        
        print("\n" + "=" * 70)
        print("✓ All tests passed!")
        print("=" * 70)
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        exit(1)
