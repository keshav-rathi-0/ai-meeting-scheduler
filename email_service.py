import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")


def send_meeting_email(to_email: str, person_name: str, title: str,
                       date_str: str, time_str: str, meet_link: str) -> bool:
    subject = f"Meeting Scheduled - {title}"

    body = f"""Hi {person_name},

A meeting has been scheduled for you.

Topic: {title}
Time: {date_str} at {time_str} (IST)
Google Meet Link: {meet_link}

Please join the meeting at the scheduled time using the link above.

Best regards,
AI Meeting Scheduler
"""

    msg = MIMEMultipart()
    msg["From"] = SMTP_USER
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_USER, to_email, msg.as_string())
        print(f"[Email] Confirmation sent to {to_email}")
        return True
    except smtplib.SMTPException as e:
        print(f"[Email] Failed to send email: {e}")
        return False
