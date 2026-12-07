import logging
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.mail import EmailMessage, get_connection
from django.db import transaction
from django.utils import timezone
from smtplib import SMTPException
from .models import PasswordResetCode
from .models import EmailVerificationCode

logger = logging.getLogger(__name__)
VERIFICATION_CODE_TTL = timedelta(minutes=10)


def _deliver_verification_email(email: str, code: str) -> bool:
    subject = "Verify your WriteBand email"
    body = (
        f"Your WriteBand email verification code is {code}.\n\n"
        "This code expires in 10 minutes. If you did not sign up for "
        "WriteBand, you can ignore this email."
    )
    try:
        connection = get_connection(fail_silently=False)
        msg = EmailMessage(
            subject=subject,
            body=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[email],
            connection=connection,
        )
        msg.send()
        return True
    except SMTPException as exc:
        logger.warning("SMTP error sending verification code to %s: %s", email, exc)
        return False


def issue_email_verification_code(user):
    code = f"{secrets.randbelow(1_000_000):06d}"
    now = timezone.now()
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
        transaction.on_commit(lambda: _deliver_verification_email(user.email, code))

def issue_password_reset_code(user):
    code = f"{secrets.randbelow(1_000_000):06d}"
    now = timezone.now()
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
        transaction.on_commit(lambda: _deliver_verification_email(user.email, code))