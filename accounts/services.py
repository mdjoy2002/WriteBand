import logging
import os
import secrets
from datetime import timedelta
from smtplib import SMTPException

import requests
from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.mail import EmailMessage, get_connection
from django.db import transaction
from django.utils import timezone

from .models import EmailVerificationCode, PasswordResetCode

logger = logging.getLogger(__name__)
VERIFICATION_CODE_TTL = timedelta(minutes=10)


def _send_via_resend(to_email: str, subject: str, text_body: str) -> bool:
    api_key = os.environ.get("RESEND_API_KEY", "").strip()
    from_email = os.environ.get("EMAIL_FROM_API", "").strip() or settings.DEFAULT_FROM_EMAIL
    if not api_key:
        return False

    resp = requests.post(
        "https://api.resend.com/emails",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "from": from_email,
            "to": [to_email],
            "subject": subject,
            "text": text_body,
        },
        timeout=15,
    )
    resp.raise_for_status()
    return True


def _send_via_brevo(to_email: str, subject: str, text_body: str) -> bool:
    api_key = os.environ.get("BREVO_API_KEY", "").strip()
    sender_email = os.environ.get("BREVO_SENDER_EMAIL", "").strip() or settings.DEFAULT_FROM_EMAIL
    sender_name = os.environ.get("BREVO_SENDER_NAME", "WriteBand").strip()
    if not api_key:
        return False

    resp = requests.post(
        "https://api.brevo.com/v3/smtp/email",
        headers={
            "api-key": api_key,
            "Content-Type": "application/json",
            "accept": "application/json",
        },
        json={
            "sender": {"name": sender_name, "email": sender_email},
            "to": [{"email": to_email}],
            "subject": subject,
            "textContent": text_body,
        },
        timeout=15,
    )
    resp.raise_for_status()
    return True


def _deliver_mail(to_email: str, subject: str, body: str, purpose: str) -> bool:
    try:
        if os.environ.get("RESEND_API_KEY", "").strip():
            _send_via_resend(to_email, subject, body)
            return True
        if os.environ.get("BREVO_API_KEY", "").strip():
            _send_via_brevo(to_email, subject, body)
            return True

        connection = get_connection(fail_silently=False)
        msg = EmailMessage(
            subject=subject,
            body=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[to_email],
            connection=connection,
        )
        msg.send()
        return True
    except (requests.RequestException, SMTPException, OSError) as exc:
        logger.warning("Failed sending %s email to %s: %s", purpose, to_email, exc)
        return False


def issue_email_verification_code(user):
    code = f"{secrets.randbelow(1_000_000):06d}"
    now = timezone.now()
    subject = "Verify your WriteBand email"
    body = (
        f"Your WriteBand email verification code is {code}.\n\n"
        "This code expires in 10 minutes. If you did not sign up for "
        "WriteBand, you can ignore this email."
    )
    with transaction.atomic():
        EmailVerificationCode.objects.update_or_create(
            user=user,
            defaults={
                "code_hash": make_password(code),
                "expires_at": now + VERIFICATION_CODE_TTL,
                "sent_at": now,
                "attempts": 0,
            },
        )
        transaction.on_commit(
            lambda: _deliver_mail(user.email, subject, body, "verification")
        )


def issue_password_reset_code(user):
    code = f"{secrets.randbelow(1_000_000):06d}"
    now = timezone.now()
    subject = "Your WriteBand password reset code"
    body = (
        f"Your WriteBand password reset code is {code}.\n\n"
        "Enter this code on the password reset page to choose a new "
        "password. It expires in 10 minutes. If you did not request "
        "this, you can ignore this email."
    )
    with transaction.atomic():
        PasswordResetCode.objects.update_or_create(
            user=user,
            defaults={
                "code_hash": make_password(code),
                "expires_at": now + VERIFICATION_CODE_TTL,
                "sent_at": now,
                "attempts": 0,
            },
        )
        transaction.on_commit(
            lambda: _deliver_mail(user.email, subject, body, "password reset")
        )