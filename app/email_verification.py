import smtplib
from email.message import EmailMessage
import os
from app.access import create_access_token

SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
EMAIL_FROM = os.getenv("EMAIL_FROM", "")
FRONTEND_BASE_URL = os.getenv("FRONTEND_BASE_URL", "http://localhost:8000")


def send_verification_email(email: str):
    """
    Надсилає лист із посиланням для підтвердження email користувача.

    - Генерує JWT токен з терміном дії 24 години.
    - Формує посилання для верифікації на основі FRONTEND_BASE_URL.
    - Створює та відправляє email через SMTP.
    - Якщо SMTP-конфігурація відсутня — виводить повідомлення у консоль і пропускає відправку.

    :param email: Email-адреса користувача, якому надсилається лист.
    :return: Згенерований токен підтвердження або None, якщо SMTP не налаштований.
    """
    if not SMTP_HOST or not SMTP_USER or not SMTP_PASSWORD or not EMAIL_FROM:
        print("SMTP config is missing, skipping email sending.")
        return None

    token = create_access_token({"sub": email}, expires_minutes=60 * 24)
    verify_link = f"{FRONTEND_BASE_URL}/auth/verify?token={token}"

    msg = EmailMessage()
    msg["Subject"] = "Verify your email"
    msg["From"] = EMAIL_FROM
    msg["To"] = email
    msg.set_content(f"Click to verify your account: {verify_link}")

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)

    return token