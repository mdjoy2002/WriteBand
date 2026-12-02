import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone

from .models import EmailVerificationCode, PasswordResetCode


VERIFICATION_CODE_TTL = timedelta(minutes=10)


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
        send_mail(
            subject="Verify your WriteBand email",
            message=(
                f"Your WriteBand email verification code is {code}.\n\n"
                "This code expires in 10 minutes. If you did not sign up for "
                "WriteBand, you can ignore this email."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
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
        send_mail(
            subject="Your WriteBand password reset code",
            message=(
                f"Your WriteBand password reset code is {code}.\n\n"
                "Enter this code on the password reset page to choose a new "
                "password. It expires in 10 minutes. If you did not request "
                "this, you can ignore this email."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
