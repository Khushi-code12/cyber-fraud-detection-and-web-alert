"""
Daily digest service for FraudSense
Handles sending daily summary emails to users
"""
import asyncio
from datetime import datetime
from database import get_all_users_with_daily_digest, get_user_analyses_last_24h
from email_service import email_service


async def send_daily_digests():
    """
    Send daily digest emails to all users who have it enabled
    This function should be called once per day (e.g., via a scheduled task)
    """
    try:
        # Get all users with daily digest enabled
        users = get_all_users_with_daily_digest()
        
        if not users:
            print("No users with daily digest enabled")
            return
        
        # Send digest to each user
        for user_id, email in users:
            try:
                # Get user's analysis statistics from last 24 hours
                stats = get_user_analyses_last_24h(user_id)
                
                # Send digest email
                digest_date = datetime.utcnow().strftime("%Y-%m-%d")
                success = email_service.send_daily_digest(
                    to_email=email,
                    total_analyses=stats["total_analyses"],
                    high_risk_count=stats["high_risk_count"],
                    suspicious_count=stats["suspicious_count"],
                    safe_count=stats["safe_count"],
                    digest_date=digest_date
                )
                
                if success:
                    print(f"Daily digest sent to {email}")
                else:
                    print(f"Failed to send daily digest to {email}")
            except Exception as e:
                print(f"Error sending digest to {email}: {str(e)}")
    except Exception as e:
        print(f"Error in send_daily_digests: {str(e)}")


def schedule_daily_digest():
    """
    Schedule daily digest to run at a specific time each day
    This is a simple implementation that can be enhanced with APScheduler
    """
    import schedule
    import time
    
    # Schedule digest to run at 9 AM UTC
    schedule.every().day.at("09:00").do(asyncio.run, send_daily_digests())
    
    # Keep the scheduler running
    while True:
        schedule.run_pending()
        time.sleep(60)
