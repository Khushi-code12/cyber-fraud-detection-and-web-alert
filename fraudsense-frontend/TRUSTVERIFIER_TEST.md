# TrustVerifier Component - Test Guide

## Test Cases for Enhanced Detection

### Phone Numbers to Test:
✅ **Trusted (Green)**
- `1800-123456` → Should show "Verified bank number"
- `1800-180-1111` → Should show "Verified government helpline"

⚠️ **Suspicious (Yellow)**
- `+911234567890` → Should show "Suspicious - Multiple reports (12)"

🚫 **Fraud (Red)**
- `+919876543210` → Should show "Confirmed scammer - OTP theft ring (45 reports)"
- `9876543210` → Should show same as above (45 reports)
- `+918765432109` → Should show "Community Verified Fraud - Loan scam (78 reports)"

### Email Addresses to Test:
✅ **Trusted (Green)**
- `secure@bank.com` → Should show "Official bank email"
- `support@official-bank.in` → Should show "Verified bank support email"

⚠️ **Suspicious (Yellow)**
- `verify.account@bankname.net` → Should show "Possible phishing (23 reports)"

🚫 **Fraud (Red)**
- `prizewinning@spam.xyz` → Should show "Community Verified Fraud - Prize scam (78 reports)"
- `noreply@urgentaction.click` → Should show "CONFIRMED FRAUD - Urgent action scam (156 reports)"
- `update@paypa1.com` → Should show "CONFIRMED FRAUD - PayPal phishing (234 reports)"

### URLs to Test:
✅ **Trusted (Green)**
- `https://genuine-bank.com` → Should show "Official website"
- `https://www.rbi.org.in` → Should show "Official RBI website"

⚠️ **Suspicious (Yellow)**
- `http://bnak-security.xyz` → Should show "Possible phishing - Domain typo (12 reports)"

🚫 **Fraud (Red)**
- `https://update-account-secure.net` → Should show "Phishing site - Account update scam (45 reports)"
- `http://paypa1.com` → Should show "CONFIRMED FRAUD - PayPal phishing (189 reports)"
- `https://amazon-security.buzz` → Should show "Fake Amazon verification page (67 reports)"
- `https://verify-aadhar-urgent.com` → Should show "CONFIRMED FRAUD - Aadhar phishing (234 reports)"

## Features Tested:

### Clear Button
- ✅ Appears only when there's text in input
- ✅ Clears both input and result when clicked
- ✅ Removes the "Unknown" result box

### Search History
- ✅ Shows all previous searches with timestamp and status
- ✅ Appears in "📈 Search History" section below results
- ✅ Shows type (Phone/Email/URL) for each search

### Duplicate Detection
- ✅ Tracks repeated searches of the same query
- ✅ Shows in "🔄 Duplicate Searches" section
- ✅ Only displays items searched more than once
- ✅ Shows count like "Searched 3 times"

### Voice Input (Senior Citizen Mode)
- ✅ 🎙️ Voice button appears only in Elder Mode
- ✅ Click to start listening (shows "🎤 Listening...")
- ✅ Voice converts to text automatically
- ✅ Pulse animation while recording

## Expected Behavior After Fix:

1. **No Unknown Results** - If email/phone/url not in database, just add to history without showing result box
2. **Clear Button** - Always shows clear button when input has text
3. **Duplicate Tracking** - Same query searched twice shows in "Duplicate Searches" as "Searched 2 times"
4. **History Tracking** - Every search appears in "Search History" with timestamp
5. **Correct Matching** - Handles both "+919876543210" and "9876543210" formats
