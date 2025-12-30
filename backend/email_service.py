"""
Email notification service for FraudSense
Handles sending email alerts and notifications to users
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Optional, List
from dotenv import load_dotenv

load_dotenv()


class EmailService:
    """Service for sending emails via SMTP"""
    
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.sender_email = os.getenv("SENDER_EMAIL", "noreply@fraudsense.com")
        self.sender_password = os.getenv("SENDER_PASSWORD", "")
        self.use_tls = os.getenv("SMTP_USE_TLS", "true").lower() == "true"
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        html_body: str,
        text_body: Optional[str] = None
    ) -> bool:
        """
        Send an email to the specified recipient
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_body: HTML email body
            text_body: Plain text email body (optional)
        
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.sender_email
            message["To"] = to_email
            
            # Attach text and HTML parts
            if text_body:
                message.attach(MIMEText(text_body, "plain"))
            message.attach(MIMEText(html_body, "html"))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls()
                
                if self.sender_password:
                    server.login(self.sender_email, self.sender_password)
                
                server.sendmail(self.sender_email, to_email, message.as_string())
            
            return True
        except Exception as e:
            print(f"Error sending email to {to_email}: {str(e)}")
            return False
    
    def send_high_risk_alert(
        self,
        to_email: str,
        message_text: str,
        risk_score: int,
        risk_level: str,
        reasons: List[str]
    ) -> bool:
        """
        Send high-risk fraud alert email
        
        Args:
            to_email: Recipient email address
            message_text: The message that triggered the alert
            risk_score: Fraud risk score (0-100)
            risk_level: Risk level (Safe, Suspicious, High Risk)
            reasons: List of fraud indicators detected
        
        Returns:
            True if email sent successfully, False otherwise
        """
        # Create message preview (first 100 chars)
        message_preview = message_text[:100] + "..." if len(message_text) > 100 else message_text
        
        # Create HTML email body
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #d32f2f;">⚠️ High Risk Message Detected</h2>
                    
                    <p>We detected a potentially fraudulent message in your account. Please review the details below:</p>
                    
                    <div style="background-color: #f5f5f5; padding: 15px; border-left: 4px solid #d32f2f; margin: 20px 0;">
                        <p><strong>Message Preview:</strong></p>
                        <p style="font-style: italic; word-break: break-word;">{message_preview}</p>
                    </div>
                    
                    <div style="background-color: #fff3cd; padding: 15px; border-radius: 4px; margin: 20px 0;">
                        <p><strong>Risk Assessment:</strong></p>
                        <ul style="margin: 10px 0;">
                            <li><strong>Risk Score:</strong> {risk_score}/100</li>
                            <li><strong>Risk Level:</strong> <span style="color: #d32f2f; font-weight: bold;">{risk_level}</span></li>
                        </ul>
                    </div>
                    
                    <div style="background-color: #f5f5f5; padding: 15px; border-radius: 4px; margin: 20px 0;">
                        <p><strong>Detected Fraud Indicators:</strong></p>
                        <ul style="margin: 10px 0;">
        """
        
        for reason in reasons:
            html_body += f"<li>{reason}</li>"
        
        html_body += """
                        </ul>
                    </div>
                    
                    <p style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd;">
                        <strong>What should you do?</strong>
                    </p>
                    <ul>
                        <li>Do not click any links or download attachments from suspicious messages</li>
                        <li>Do not share personal or financial information</li>
                        <li>Report the message to the appropriate authorities if needed</li>
                        <li>Review your account security settings</li>
                    </ul>
                    
                    <p style="margin-top: 30px; color: #666; font-size: 12px;">
                        This is an automated alert from FraudSense. If you believe this is a false positive, 
                        you can adjust your notification preferences in your account settings.
                    </p>
                </div>
            </body>
        </html>
        """
        
        # Create plain text version
        text_body = f"""
High Risk Message Detected

We detected a potentially fraudulent message in your account.

Message Preview:
{message_preview}

Risk Assessment:
- Risk Score: {risk_score}/100
- Risk Level: {risk_level}

Detected Fraud Indicators:
{chr(10).join(f"- {reason}" for reason in reasons)}

What should you do?
- Do not click any links or download attachments from suspicious messages
- Do not share personal or financial information
- Report the message to the appropriate authorities if needed
- Review your account security settings

This is an automated alert from FraudSense.
        """
        
        return self.send_email(
            to_email=to_email,
            subject="⚠️ High Risk Message Detected - FraudSense Alert",
            html_body=html_body,
            text_body=text_body
        )
    
    def send_daily_digest(
        self,
        to_email: str,
        total_analyses: int,
        high_risk_count: int,
        suspicious_count: int,
        safe_count: int,
        digest_date: str
    ) -> bool:
        """
        Send daily digest email with analysis summary
        
        Args:
            to_email: Recipient email address
            total_analyses: Total number of analyses in the digest period
            high_risk_count: Number of high-risk analyses
            suspicious_count: Number of suspicious analyses
            safe_count: Number of safe analyses
            digest_date: Date of the digest (e.g., "2024-01-15")
        
        Returns:
            True if email sent successfully, False otherwise
        """
        # Create HTML email body
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #1976d2;">📊 FraudSense Daily Digest</h2>
                    
                    <p>Here's a summary of your fraud analysis activity for {digest_date}:</p>
                    
                    <div style="background-color: #f5f5f5; padding: 20px; border-radius: 4px; margin: 20px 0;">
                        <h3 style="margin-top: 0; color: #1976d2;">Analysis Summary</h3>
                        
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin: 15px 0;">
                            <div style="background-color: white; padding: 15px; border-radius: 4px; border-left: 4px solid #1976d2;">
                                <p style="margin: 0; color: #666; font-size: 12px;">Total Analyses</p>
                                <p style="margin: 5px 0 0 0; font-size: 24px; font-weight: bold; color: #1976d2;">{total_analyses}</p>
                            </div>
                            
                            <div style="background-color: white; padding: 15px; border-radius: 4px; border-left: 4px solid #d32f2f;">
                                <p style="margin: 0; color: #666; font-size: 12px;">High Risk</p>
                                <p style="margin: 5px 0 0 0; font-size: 24px; font-weight: bold; color: #d32f2f;">{high_risk_count}</p>
                            </div>
                            
                            <div style="background-color: white; padding: 15px; border-radius: 4px; border-left: 4px solid #ff9800;">
                                <p style="margin: 0; color: #666; font-size: 12px;">Suspicious</p>
                                <p style="margin: 5px 0 0 0; font-size: 24px; font-weight: bold; color: #ff9800;">{suspicious_count}</p>
                            </div>
                            
                            <div style="background-color: white; padding: 15px; border-radius: 4px; border-left: 4px solid #4caf50;">
                                <p style="margin: 0; color: #666; font-size: 12px;">Safe</p>
                                <p style="margin: 5px 0 0 0; font-size: 24px; font-weight: bold; color: #4caf50;">{safe_count}</p>
                            </div>
                        </div>
                    </div>
                    
                    <p style="margin-top: 30px;">
                        Stay vigilant and report any suspicious activity. For more details, 
                        <a href="https://fraudsense.example.com/dashboard" style="color: #1976d2; text-decoration: none;">visit your dashboard</a>.
                    </p>
                    
                    <p style="margin-top: 30px; color: #666; font-size: 12px;">
                        You're receiving this email because you have daily digest notifications enabled. 
                        You can change your notification preferences in your account settings.
                    </p>
                </div>
            </body>
        </html>
        """
        
        # Create plain text version
        text_body = f"""
FraudSense Daily Digest

Here's a summary of your fraud analysis activity for {digest_date}:

Analysis Summary:
- Total Analyses: {total_analyses}
- High Risk: {high_risk_count}
- Suspicious: {suspicious_count}
- Safe: {safe_count}

Stay vigilant and report any suspicious activity.

You're receiving this email because you have daily digest notifications enabled.
You can change your notification preferences in your account settings.
        """
        
        return self.send_email(
            to_email=to_email,
            subject=f"📊 FraudSense Daily Digest - {digest_date}",
            html_body=html_body,
            text_body=text_body
        )


# Global email service instance
email_service = EmailService()
