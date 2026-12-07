
import logging
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.mail import EmailMessage, get_connection
from django.db import transaction
from django.utils import timezone

from .backends import EmailDeliveryError
from .models import PasswordResetCode, EmailVerificationCode

logger = logging.getLogger(__name__)

VERIFICATION_CODE_TTL = timedelta(minutes=10)


def _deliver_code_email(email, code, subject, purpose):
    body = (
        f"Your WriteBand {purpose} code is {code}.\n\n"
        "This code expires in 10 minutes. "
        "If you did not request this, you can ignore this email."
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

        sent = msg.send(fail_silently=False)

        if sent != 1:
            raise EmailDeliveryError("The email backend did not accept the message.")
        logger.info("Email backend accepted %s email", purpose)
        return True
    except EmailDeliveryError:
        logger.error("Failed to deliver %s email", purpose)
        raise
    except Exception as exc:
        smtp_code = getattr(exc, "smtp_code", None)
        logger.error(
            "Failed to deliver %s email (error_type=%s, smtp_code=%s)",
            purpose,
            type(exc).__name__,
            smtp_code,
        )
        raise EmailDeliveryError("Email delivery failed.") from exc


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

        transaction.on_commit(
            lambda: _deliver_code_email(
                user.email,
                code,
                "Verify your WriteBand email",
                "email verification",
            )
        )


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

        transaction.on_commit(
            lambda: _deliver_code_email(
                user.email,
                code,
                "Reset your WriteBand password",
                "password reset",
            )
        )
