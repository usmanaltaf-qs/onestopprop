import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from decimal import Decimal

from app.config import settings


async def send_email(
    to_email: str,
    subject: str,
    html_content: str,
    text_content: Optional[str] = None
) -> bool:
    """
    Send an email via SMTP.
    Returns True if successful, False otherwise.
    """
    try:
        message = MIMEMultipart("alternative")
        message["From"] = settings.smtp_from
        message["To"] = to_email
        message["Subject"] = subject
        
        # Add plain text version
        if text_content:
            part1 = MIMEText(text_content, "plain")
            message.attach(part1)
        
        # Add HTML version
        part2 = MIMEText(html_content, "html")
        message.attach(part2)
        
        # Connect and send
        if settings.smtp_tls:
            smtp = aiosmtplib.SMTP(
                hostname=settings.smtp_host,
                port=settings.smtp_port,
                use_tls=True
            )
        else:
            smtp = aiosmtplib.SMTP(
                hostname=settings.smtp_host,
                port=settings.smtp_port
            )
        
        async with smtp:
            if settings.smtp_user and settings.smtp_password:
                await smtp.login(settings.smtp_user, settings.smtp_password)
            await smtp.send_message(message)
        
        return True
        
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False


async def send_reminder_email(
    to_email: str,
    user_name: str,
    service: str,
    current_provider: str,
    current_cost: Decimal,
    best_provider: str,
    best_cost: Decimal,
    annual_saving: Decimal,
    days_until_expiry: int,
    service_url: str,
    snooze_url: str
) -> bool:
    """
    Send a contract expiry reminder email.
    """
    subject = f"Your {service.replace('_', ' ').title()} contract expires in {days_until_expiry} days"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ text-align: center; padding: 20px 0; border-bottom: 2px solid #1a6b4a; }}
            .logo {{ font-size: 24px; font-weight: bold; color: #1a6b4a; }}
            .content {{ padding: 30px 0; }}
            .savings-box {{ background: #e8f5e9; border: 1px solid #1a6b4a; border-radius: 8px; padding: 20px; margin: 20px 0; text-align: center; }}
            .savings-amount {{ font-size: 32px; font-weight: bold; color: #1a6b4a; }}
            .comparison {{ display: table; width: 100%; margin: 20px 0; }}
            .comparison-item {{ display: table-cell; width: 50%; padding: 15px; text-align: center; }}
            .current {{ background: #f5f5f5; }}
            .best {{ background: #e8f5e9; }}
            .btn {{ display: inline-block; padding: 12px 30px; background: #1a6b4a; color: white; text-decoration: none; border-radius: 6px; font-weight: bold; margin: 10px 5px; }}
            .btn-secondary {{ background: #666; }}
            .footer {{ text-align: center; padding: 20px 0; border-top: 1px solid #ddd; color: #666; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="logo">OneStopProp</div>
            </div>
            
            <div class="content">
                <p>Hi {user_name or 'there'},</p>
                
                <p>Your <strong>{service.replace('_', ' ')}</strong> contract with <strong>{current_provider}</strong> 
                expires in <strong>{days_until_expiry} days</strong>.</p>
                
                <p>We found a better deal that could save you money!</p>
                
                <div class="savings-box">
                    <p style="margin: 0; color: #666;">Estimated Annual Savings</p>
                    <div class="savings-amount">£{annual_saving:.2f}</div>
                </div>
                
                <div class="comparison">
                    <div class="comparison-item current">
                        <p style="margin: 0; color: #666; font-size: 12px;">CURRENT</p>
                        <p style="margin: 5px 0; font-weight: bold;">{current_provider}</p>
                        <p style="margin: 0; font-size: 24px; font-weight: bold;">£{current_cost:.2f}/mo</p>
                    </div>
                    <div class="comparison-item best">
                        <p style="margin: 0; color: #1a6b4a; font-size: 12px;">💡 BEST DEAL</p>
                        <p style="margin: 5px 0; font-weight: bold;">{best_provider}</p>
                        <p style="margin: 0; font-size: 24px; font-weight: bold; color: #1a6b4a;">£{best_cost:.2f}/mo</p>
                    </div>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{service_url}" class="btn">View All Deals</a>
                    <a href="{snooze_url}" class="btn btn-secondary">Remind Me Later</a>
                </div>
                
                <p style="color: #666; font-size: 14px;">
                    Don't get stuck on expensive rolling rates. Compare deals now and switch before your contract ends.
                </p>
            </div>
            
            <div class="footer">
                <p>OneStopProp - Your Property Setup Companion</p>
                <p>You're receiving this because you have reminders enabled for your {service.replace('_', ' ')} contract.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    text_content = f"""
Hi {user_name or 'there'},

Your {service.replace('_', ' ')} contract with {current_provider} expires in {days_until_expiry} days.

We found a better deal that could save you £{annual_saving:.2f} per year!

Current: {current_provider} - £{current_cost:.2f}/month
Best Deal: {best_provider} - £{best_cost:.2f}/month

View all deals: {service_url}
Remind me later: {snooze_url}

Don't get stuck on expensive rolling rates. Compare deals now and switch before your contract ends.

---
OneStopProp - Your Property Setup Companion
"""
    
    return await send_email(to_email, subject, html_content, text_content)
