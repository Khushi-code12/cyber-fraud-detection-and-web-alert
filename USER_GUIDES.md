# FraudSense User Guides

Complete guides for using FraudSense features including notifications, data export, analytics, and admin dashboard.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Notification Preferences](#notification-preferences)
3. [Data Export](#data-export)
4. [Analytics and Reporting](#analytics-and-reporting)
5. [Admin Dashboard](#admin-dashboard)
6. [FAQ](#faq)

---

## Getting Started

### Creating Your Account

1. Visit the FraudSense login page
2. Click "Sign Up" or "Create Account"
3. Enter your email address
4. Create a strong password (minimum 8 characters)
5. Click "Create Account"
6. You'll receive a confirmation email (check spam folder if needed)
7. Click the confirmation link in the email
8. You're ready to start analyzing messages!

### First Login

1. Go to the FraudSense login page
2. Enter your email and password
3. Click "Login"
4. You'll be taken to the Dashboard
5. Start analyzing messages by clicking "Analyze Message"

### Dashboard Overview

The Dashboard shows:
- **Recent Analyses**: Your last 10 analyzed messages
- **Statistics**: Total analyses, high-risk count, average score
- **Quick Actions**: Analyze message, view analytics, export data
- **Notifications**: Recent alerts and updates

---

## Notification Preferences

### What Are Notifications?

Notifications alert you when FraudSense detects high-risk messages. You can receive alerts via:
- **Email**: Sent to your registered email address
- **SMS**: Sent to your phone (if configured)
- **In-App**: Shown in the dashboard

### Accessing Notification Settings

1. Click your profile icon in the top-right corner
2. Select "Settings" or "Preferences"
3. Click "Notifications"
4. You'll see the Notification Preferences page

### Configuring Email Notifications

#### Enable/Disable Email Alerts

1. Go to Notification Preferences
2. Find the "Email Notifications" section
3. Toggle "Email Enabled" on or off
4. Click "Save Changes"

#### Email Address

1. Go to Notification Preferences
2. Find "Email Address" field
3. Enter or update your email
4. Click "Save Changes"
5. You'll receive a confirmation email at the new address

#### Alert Types

Choose which types of alerts to receive:

- **High-Risk Alerts**: Notified when a message is flagged as "High Risk"
- **Suspicious Alerts**: Notified when a message is flagged as "Suspicious"
- **Daily Digest**: Receive a summary email each day at 9 AM

#### Configuring Alert Types

1. Go to Notification Preferences
2. Check/uncheck the alert types you want
3. Click "Save Changes"

### Daily Digest

The Daily Digest email includes:
- **Summary**: Total messages analyzed, high-risk count
- **Top Threats**: Most common fraud types detected
- **Statistics**: Risk score distribution
- **Trends**: Changes from previous day

#### Enable Daily Digest

1. Go to Notification Preferences
2. Toggle "Daily Digest" on
3. Select preferred time (default: 9 AM)
4. Click "Save Changes"

### SMS Notifications (Optional)

#### Enable SMS Alerts

1. Go to Notification Preferences
2. Find "SMS Notifications" section
3. Toggle "SMS Enabled" on
4. Enter your phone number (with country code, e.g., +1-555-123-4567)
5. Click "Save Changes"
6. You'll receive a verification code via SMS
7. Enter the code to confirm

#### SMS Alert Types

- **High-Risk Only**: Only receive SMS for high-risk messages
- **All Alerts**: Receive SMS for all alerts

### Notification Examples

#### High-Risk Alert Email

```
Subject: ⚠️ High Risk Message Detected

Hi [Name],

FraudSense detected a high-risk message:

Message: "Click here to claim your prize! Limited time offer!"
Risk Score: 85/100
Risk Level: High Risk

Detected Indicators:
- Urgency-based language
- Reward language
- Suspicious links

View Details: [Link to analysis]

Best regards,
FraudSense Team
```

#### Daily Digest Email

```
Subject: 📊 Your Daily FraudSense Summary

Hi [Name],

Here's your FraudSense summary for January 15, 2024:

📈 Statistics:
- Total Messages Analyzed: 42
- High-Risk Messages: 8 (19%)
- Suspicious Messages: 12 (29%)
- Safe Messages: 22 (52%)

🎯 Top Threats:
1. Cryptocurrency Scams (5 detected)
2. Romance Scams (3 detected)
3. Job Offer Scams (2 detected)

📊 Trends:
- High-risk messages: ↑ 2 from yesterday
- Average risk score: 42/100

View Full Analytics: [Link]

Best regards,
FraudSense Team
```

### Troubleshooting Notifications

#### Not Receiving Emails

1. Check your email address in Notification Preferences
2. Check your spam/junk folder
3. Add noreply@fraudsense.com to your contacts
4. Verify email notifications are enabled
5. Try sending a test email from settings

#### Receiving Too Many Notifications

1. Go to Notification Preferences
2. Uncheck "Suspicious Alerts" to only get high-risk alerts
3. Disable "Daily Digest" if you don't need it
4. Adjust alert frequency settings

#### Wrong Email Address

1. Go to Notification Preferences
2. Update the email address
3. Confirm the new email address
4. Old email will no longer receive notifications

---

## Data Export

### Why Export Data?

Export your analysis history to:
- Keep personal records
- Share with colleagues or security team
- Analyze trends in external tools
- Comply with data retention policies
- Create reports for management

### Accessing Export

1. Click "Export" in the main navigation
2. Or go to Dashboard → "Export Data" button
3. You'll see the Export page

### Export Options

#### Date Range

1. Click "Start Date" and select the beginning date
2. Click "End Date" and select the ending date
3. Default: Last 30 days

#### Risk Level Filter

Choose which messages to include:
- **All**: Include all messages
- **High Risk Only**: Only high-risk messages
- **Suspicious & High Risk**: Exclude safe messages
- **Safe Only**: Only safe messages

#### Export Format

Choose how to download your data:

**CSV Format**
- Best for: Spreadsheets, data analysis
- Includes: Message text, score, risk level, timestamp
- File size: Smaller
- Opens in: Excel, Google Sheets, etc.

**PDF Format**
- Best for: Reports, sharing, printing
- Includes: Summary page, charts, detailed list
- File size: Larger
- Opens in: PDF readers

### Exporting to CSV

1. Go to Export page
2. Select date range
3. Select risk levels to include
4. Click "Export as CSV"
5. File will download as `analyses_YYYY-MM-DD.csv`
6. Open in Excel or Google Sheets

#### CSV File Contents

```
Message,Risk Score,Risk Level,Timestamp,Detected Indicators
"Click here to win!",85,High Risk,2024-01-15 10:30:00,"Urgency, Reward language"
"Check this out",45,Suspicious,2024-01-15 09:15:00,"Suspicious link"
"Hello there",15,Safe,2024-01-15 08:00:00,"None"
```

### Exporting to PDF

1. Go to Export page
2. Select date range
3. Select risk levels to include
4. Click "Export as PDF"
5. File will download as `analyses_YYYY-MM-DD.pdf`
6. Open in PDF reader or print

#### PDF Report Contents

**Page 1 - Summary**
- Export date and date range
- Total messages analyzed
- Risk distribution (pie chart)
- Top threats (bar chart)
- Average risk score

**Page 2+ - Detailed List**
- Message text
- Risk score and level
- Detected indicators
- Timestamp
- Analysis details

### Scheduling Regular Exports

1. Go to Export page
2. Click "Schedule Export"
3. Select frequency: Daily, Weekly, or Monthly
4. Select format: CSV or PDF
5. Choose delivery method: Email or Download
6. Click "Schedule"

### Managing Exports

1. Go to Export page
2. Click "My Exports" tab
3. View all scheduled and completed exports
4. Download previous exports
5. Edit or delete scheduled exports

### Export Examples

#### CSV Export Example

```csv
Message,Risk Score,Risk Level,Timestamp,Detected Indicators,Crypto Scam,Romance Scam,Job Scam,Investment Fraud
"Invest in Bitcoin now!",92,High Risk,2024-01-15 10:30:00,"Urgency, Investment language, Crypto keywords",Yes,No,No,Yes
"I love you, send money",78,High Risk,2024-01-15 09:15:00,"Emotional manipulation, Money request",No,Yes,No,No
"Job opportunity available",55,Suspicious,2024-01-15 08:00:00,"Job keywords, Upfront payment",No,No,Yes,No
```

#### PDF Report Example

```
═══════════════════════════════════════════════════════════
                    FRAUDSENSE ANALYSIS REPORT
═══════════════════════════════════════════════════════════

Report Date: January 15, 2024
Analysis Period: January 1 - January 15, 2024
Total Messages Analyzed: 1,250

SUMMARY STATISTICS
─────────────────────────────────────────────────────────
High Risk Messages:        312 (25%)
Suspicious Messages:       450 (36%)
Safe Messages:             488 (39%)
Average Risk Score:        42/100

TOP THREATS DETECTED
─────────────────────────────────────────────────────────
1. Cryptocurrency Scams:   156 (12.5%)
2. Job Offer Scams:        234 (18.7%)
3. Romance Scams:          89 (7.1%)
4. Investment Fraud:       145 (11.6%)

DETAILED ANALYSIS
─────────────────────────────────────────────────────────
[Detailed list of all messages with scores and indicators]
```

---

## Analytics and Reporting

### What Is Analytics?

Analytics shows you trends and patterns in fraud detection:
- How many messages you've analyzed
- Types of fraud most common
- Risk score trends over time
- Comparison with previous periods

### Accessing Analytics

1. Click "Analytics" in the main navigation
2. Or go to Dashboard → "View Analytics" button
3. You'll see the Analytics page

### Analytics Dashboard

The Analytics page shows:

#### Overview Cards
- **Total Analyses**: All-time total
- **This Month**: Analyses in current month
- **High-Risk Count**: Total high-risk messages
- **Average Score**: Average risk score

#### Fraud Trends Chart
- X-axis: Date (daily, weekly, or monthly)
- Y-axis: Number of messages
- Shows: High-risk, suspicious, and safe messages
- Hover for details

#### Top Threats
- Bar chart showing fraud types
- Percentages for each type
- Trend indicators (up/down/stable)

#### Risk Distribution
- Pie chart showing risk levels
- Percentages for each level
- Click to filter

### Filtering Analytics

#### Date Range

1. Click "Date Range" dropdown
2. Select preset: Last 7 days, Last 30 days, Last 90 days, Custom
3. Or select custom start and end dates
4. Analytics will update automatically

#### Granularity

Choose how to group data:
- **Daily**: See trends day-by-day
- **Weekly**: See trends week-by-week
- **Monthly**: See trends month-by-month

#### Threat Type

Filter by specific fraud types:
- Cryptocurrency Scams
- Romance Scams
- Job Offer Scams
- Investment Fraud
- All Types

### Understanding the Charts

#### Fraud Trends Chart

```
Messages Analyzed Over Time

100 |     ╱╲
    |    ╱  ╲    ╱╲
 75 |   ╱    ╲  ╱  ╲
    |  ╱      ╲╱    ╲
 50 | ╱                ╲
    |╱                  ╲
 25 |
    |
  0 └─────────────────────────
    Jan 1  Jan 8  Jan 15  Jan 22

Legend:
─── High Risk
─── Suspicious
─── Safe
```

#### Top Threats

```
Cryptocurrency Scams    ████████████ 156 (12.5%)
Job Offer Scams         ██████████████████ 234 (18.7%)
Romance Scams           ██████ 89 (7.1%)
Investment Fraud        ███████████ 145 (11.6%)
Other                   ████████████████ 626 (50.1%)
```

### Exporting Analytics

1. Go to Analytics page
2. Click "Export Report" button
3. Choose format: PDF or CSV
4. Click "Download"
5. Report will include all current filters

### Analytics Examples

#### Weekly Trend Analysis

```
Week of Jan 8-14, 2024

Monday:    45 messages (8 high-risk)
Tuesday:   52 messages (9 high-risk)
Wednesday: 48 messages (7 high-risk)
Thursday:  61 messages (12 high-risk)
Friday:    58 messages (11 high-risk)
Saturday:  35 messages (5 high-risk)
Sunday:    42 messages (6 high-risk)

Total: 341 messages (58 high-risk, 17% rate)
```

#### Threat Comparison

```
Threat Type Comparison: Last 30 Days vs Previous 30 Days

Cryptocurrency Scams:
  Last 30 days:     156 messages
  Previous 30 days: 142 messages
  Change:           +14 (+9.9%) ↑

Romance Scams:
  Last 30 days:     89 messages
  Previous 30 days: 95 messages
  Change:           -6 (-6.3%) ↓

Job Offer Scams:
  Last 30 days:     234 messages
  Previous 30 days: 198 messages
  Change:           +36 (+18.2%) ↑
```

---

## Admin Dashboard

### Admin Access

Only administrators can access the Admin Dashboard. If you need admin access, contact your system administrator.

### Accessing Admin Dashboard

1. Log in with your admin account
2. Click "Admin" in the main navigation
3. Or go to Dashboard → "Admin Dashboard" button
4. You'll see the Admin Dashboard

### Admin Dashboard Overview

The Admin Dashboard shows:

#### System Statistics
- **Total Users**: Number of registered users
- **Total Analyses**: All analyses across all users
- **Fraud Detection Rate**: Percentage of high-risk messages
- **Average Response Time**: API response time

#### System Health
- **Database Status**: Healthy/Warning/Error
- **API Status**: Healthy/Warning/Error
- **Cache Status**: Healthy/Warning/Error

#### Recent Activity
- Latest user actions
- Login attempts
- Analysis submissions
- Configuration changes

### User Management

#### Viewing Users

1. Go to Admin Dashboard
2. Click "Users" tab
3. You'll see a list of all users
4. Use search to find specific users
5. Click on a user to see details

#### User Details

For each user, you can see:
- Email address
- Account creation date
- Last login date
- Total analyses performed
- Account status (active/disabled)
- Notification preferences
- Recent analyses

#### Searching Users

1. Go to Users tab
2. Enter email or name in search box
3. Results update automatically
4. Click on user to view details

#### Disabling Users

1. Go to Users tab
2. Find the user to disable
3. Click "Disable" button
4. Confirm the action
5. User account is now disabled
6. User cannot log in

#### Resetting User Password

1. Go to Users tab
2. Find the user
3. Click "Reset Password"
4. Enter new temporary password
5. User will be prompted to change password on next login

### Audit Logs

#### Accessing Audit Logs

1. Go to Admin Dashboard
2. Click "Audit Logs" tab
3. You'll see all system activities

#### Audit Log Information

Each log entry shows:
- **User**: Who performed the action
- **Action**: What was done (login, analyze, export, etc.)
- **Resource**: What was affected
- **Timestamp**: When it happened
- **IP Address**: Where the request came from
- **Status**: Success or failure
- **Details**: Additional information

#### Filtering Audit Logs

1. Go to Audit Logs tab
2. Use filters:
   - **User**: Filter by specific user
   - **Action**: Filter by action type
   - **Date Range**: Filter by date
   - **Status**: Filter by success/failure
3. Click "Apply Filters"

#### Audit Log Examples

```
User: john@example.com
Action: login
Timestamp: 2024-01-15 10:30:00
IP Address: 192.168.1.100
Status: success

User: jane@example.com
Action: analyze
Timestamp: 2024-01-15 10:25:00
Resource: message_12345
Status: success
Details: Risk Score: 85, Risk Level: High Risk

User: admin@example.com
Action: disable_user
Timestamp: 2024-01-15 10:20:00
Resource: user_67890
Status: success
Details: User account disabled
```

### System Monitoring

#### Performance Metrics

1. Go to Admin Dashboard
2. Click "Monitoring" tab
3. View performance metrics:
   - Page load time
   - API response time
   - Database query time
   - Cache hit rate
   - Error rate
   - Active users

#### Alerts

1. Go to Monitoring tab
2. View active alerts
3. Alerts show:
   - Alert type (performance, error, etc.)
   - Severity (info, warning, critical)
   - Timestamp
   - Details

#### Alert Examples

```
⚠️ WARNING: High API Response Time
Timestamp: 2024-01-15 10:30:00
Average Response Time: 1,250ms (threshold: 1,000ms)
Affected Endpoints: /analyze, /admin/users

🔴 CRITICAL: Database Connection Pool Exhausted
Timestamp: 2024-01-15 10:25:00
Active Connections: 20/20
Recommendation: Increase pool size or restart service

ℹ️ INFO: Cache Hit Rate Low
Timestamp: 2024-01-15 10:20:00
Cache Hit Rate: 45% (target: 70%)
Recommendation: Review cache configuration
```

### Admin Reports

#### Generating Reports

1. Go to Admin Dashboard
2. Click "Reports" tab
3. Select report type:
   - User Activity Report
   - System Performance Report
   - Security Report
   - Fraud Statistics Report
4. Select date range
5. Click "Generate Report"
6. Download as PDF or CSV

#### Report Contents

**User Activity Report**
- Total users
- New users this period
- Active users
- User engagement metrics
- Top users by analysis count

**System Performance Report**
- API response times
- Database performance
- Cache efficiency
- Error rates
- Uptime percentage

**Security Report**
- Failed login attempts
- Rate limit violations
- Suspicious activities
- User access changes
- Audit log summary

**Fraud Statistics Report**
- Total analyses
- Fraud detection rate
- Top fraud types
- Risk score distribution
- Trends and patterns

---

## FAQ

### General Questions

**Q: What is FraudSense?**
A: FraudSense is an AI-powered fraud detection system that analyzes messages for fraud indicators and alerts you to potential threats.

**Q: How accurate is FraudSense?**
A: FraudSense uses advanced detection rules and machine learning to identify fraud patterns. Accuracy varies by fraud type but averages 85-95% for high-risk messages.

**Q: Can I analyze any type of message?**
A: Yes, you can analyze text messages, emails, social media messages, or any text content up to 1,000 characters.

**Q: How long does analysis take?**
A: Most analyses complete in under 200ms. You'll see results immediately.

### Account & Security

**Q: How do I reset my password?**
A: Go to the login page and click "Forgot Password". Enter your email and follow the instructions.

**Q: Is my data secure?**
A: Yes, all data is encrypted in transit and at rest. We comply with GDPR, CCPA, and other privacy regulations.

**Q: Can I delete my account?**
A: Yes, go to Settings → Account → Delete Account. This will permanently delete your account and all data.

**Q: What happens to my data if I delete my account?**
A: All personal data is deleted within 30 days. Audit logs may be retained for compliance purposes.

### Notifications

**Q: Why am I not receiving email notifications?**
A: Check your spam folder, verify your email address in settings, and ensure email notifications are enabled.

**Q: Can I change when I receive the daily digest?**
A: Yes, go to Notification Preferences and select your preferred time.

**Q: How do I unsubscribe from notifications?**
A: Go to Notification Preferences and toggle off the notification types you don't want.

**Q: Can I receive SMS notifications?**
A: Yes, if SMS notifications are enabled. Go to Notification Preferences to set up SMS.

### Data Export

**Q: What formats can I export?**
A: You can export as CSV (for spreadsheets) or PDF (for reports).

**Q: How far back can I export data?**
A: You can export any date range from your account creation date.

**Q: Can I schedule automatic exports?**
A: Yes, go to Export page and click "Schedule Export" to set up daily, weekly, or monthly exports.

**Q: How large can exported files be?**
A: There's no size limit, but very large exports may take a few minutes to generate.

### Analytics

**Q: What time period does analytics cover?**
A: Analytics covers your entire account history. You can filter by any date range.

**Q: Can I compare different time periods?**
A: Yes, use the date range filter to select different periods and compare trends.

**Q: What do the threat categories mean?**
A: Each category represents a type of fraud (cryptocurrency scams, romance scams, etc.). See the design document for details.

**Q: How is the fraud detection rate calculated?**
A: It's the percentage of high-risk messages out of total messages analyzed.

### Admin Features

**Q: How do I become an admin?**
A: Contact your system administrator to request admin access.

**Q: What can admins do?**
A: Admins can view all users, manage accounts, view audit logs, and monitor system performance.

**Q: Can I disable a user account?**
A: Yes, go to Admin Dashboard → Users, find the user, and click "Disable".

**Q: How do I view audit logs?**
A: Go to Admin Dashboard → Audit Logs. You can filter by user, action, date, and status.

**Q: What information is in audit logs?**
A: Audit logs record all user actions including logins, analyses, exports, and account changes.

### Technical Issues

**Q: The app is loading slowly. What should I do?**
A: Try clearing your browser cache, disabling browser extensions, or using a different browser.

**Q: I'm getting an error message. What does it mean?**
A: See the error message details. Common errors include invalid input, network issues, or server errors.

**Q: The analysis result seems wrong. What should I do?**
A: You can report incorrect results to support@fraudsense.com with the message text and expected result.

**Q: Can I use FraudSense on mobile?**
A: Yes, FraudSense is responsive and works on mobile browsers. A native app is coming soon.

### Billing & Support

**Q: Is FraudSense free?**
A: FraudSense offers a free tier with limited analyses. Premium plans are available for higher usage.

**Q: How do I upgrade my plan?**
A: Go to Settings → Billing → Plans and select your desired plan.

**Q: How do I contact support?**
A: Email support@fraudsense.com or use the chat widget in the app.

**Q: What's your support response time?**
A: We aim to respond to all support requests within 24 hours.

---

## Getting Help

### Support Channels

- **Email**: support@fraudsense.com
- **Chat**: Click the chat widget in the app
- **Documentation**: https://docs.fraudsense.com
- **Community Forum**: https://community.fraudsense.com

### Reporting Issues

When reporting an issue, include:
1. What you were trying to do
2. What happened (error message, unexpected behavior)
3. What you expected to happen
4. Screenshots or error details
5. Your browser and device information

### Feature Requests

Have an idea for a new feature? Submit it at:
https://fraudsense.com/feature-requests

---

## Additional Resources

- **API Documentation**: See API_DOCUMENTATION.md
- **Deployment Guide**: See DEPLOYMENT_GUIDE.md
- **Security Best Practices**: See SECURITY.md
- **Video Tutorials**: https://youtube.com/fraudsense
- **Blog**: https://blog.fraudsense.com

---

Last Updated: January 2024
