import json
import os
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Optional

DEV_MAILBOX_FILE = (
    Path("/tmp/.dev_mailbox.json")
    if os.getenv("VERCEL")
    else Path(__file__).resolve().parent.parent / ".dev_mailbox.json"
)


def record_to_dev_mailbox(to_email: str, subject: str, body_text: str, reset_token: Optional[str] = None):
    """Appends simulated email records to .dev_mailbox.json for local development and testing."""
    records = []
    if DEV_MAILBOX_FILE.exists():
        try:
            with open(DEV_MAILBOX_FILE, "r", encoding="utf-8") as f:
                records = json.load(f)
        except Exception:
            records = []

    records.append({
        "timestamp": datetime.utcnow().isoformat(),
        "to": to_email,
        "subject": subject,
        "reset_token": reset_token,
        "body": body_text
    })

    # Keep the last 100 entries
    records = records[-100:]

    try:
        with open(DEV_MAILBOX_FILE, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2)
    except Exception as e:
        print(f"[MailService] Warning: Could not write to .dev_mailbox.json: {e}")


def send_password_reset_email(to_email: str, reset_token: str, frontend_url: Optional[str] = None) -> bool:
    """
    Sends a two-step password reset email.
    If SMTP server is configured, sends via SMTP.
    Otherwise, logs to .dev_mailbox.json seamlessly.
    """
    if not frontend_url:
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")

    reset_link = f"{frontend_url}/reset-password?token={reset_token}&email={to_email}"
    subject = "TrustShield AI - Password Reset Request"
    body_text = (
        f"Hello,\n\n"
        f"You recently requested to reset your password for TrustShield AI.\n\n"
        f"Your Reset Token: {reset_token}\n\n"
        f"Or click the link below to set a new password:\n{reset_link}\n\n"
        f"This token will expire in 30 minutes. If you did not make this request, please ignore this email.\n\n"
        f"Stay safe,\nTrustShield AI Security Team\n"
    )

    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_password = os.getenv("SMTP_PASSWORD", "").strip()
    from_email = os.getenv("EMAILS_FROM", "noreply@trustshield.ai")

    if smtp_host and smtp_user:
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = from_email
            msg["To"] = to_email
            msg.attach(MIMEText(body_text, "plain"))

            with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                server.sendmail(from_email, [to_email], msg.as_string())
            return True
        except Exception as e:
            print(f"[MailService] SMTP send error ({e}), falling back to dev mailbox...")

    # Fallback to dev mailbox
    record_to_dev_mailbox(to_email, subject, body_text, reset_token)
    print(f"[MailService] Password reset token for {to_email} saved to .dev_mailbox.json: {reset_token}")
    return True

