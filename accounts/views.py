from datetime import timedelta
import logging
from smtplib import SMTPException

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.views import redirect_to_login
from django.db import transaction
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (
    EmailVerificationForm,
    ProfileForm,
    PasswordResetOTPForm,
    PasswordResetRequestForm,
    RegistrationForm,
    ResendVerificationForm,
)
from .models import EmailVerificationCode, PasswordResetCode
from .services import issue_email_verification_code, issue_password_reset_code


VERIFICATION_MAX_ATTEMPTS = 5
VERIFICATION_RESEND_DELAY = timedelta(seconds=60)
PASSWORD_RESET_MAX_ATTEMPTS = 5
PASSWORD_RESET_RESEND_DELAY = timedelta(seconds=60)
logger = logging.getLogger(__name__)


def index(request):
    if request.user.is_authenticated:
        return redirect("dashboard:index")
    return redirect("accounts:login")

import socket
from smtplib import SMTPAuthenticationError, SMTPException, SMTPRecipientsRefused

def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard:index")

    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                user = form.save(commit=False)
                user.is_active = False
                user.save()
                issue_email_verification_code(user)
        except SMTPAuthenticationError as exc:
            logger.exception("SMTP authentication failed during registration.")
            form.add_error(
                None,
                f"Email login failed (code {exc.smtp_code}). Check EMAIL_HOST_USER and App Password.",
            )
        except SMTPRecipientsRefused as exc:
            logger.exception("Recipient rejected during registration: %s", exc.recipients)
            form.add_error(None, "The email address was rejected by the mail server.")
        except SMTPException as exc:
            logger.exception("SMTP protocol error during registration.")
            form.add_error(None, f"Mail server error ({exc.__class__.__name__}): {exc}")
        except (socket.gaierror, TimeoutError, ConnectionRefusedError, OSError) as exc:
            logger.exception("Network/socket error sending verification email.")
            errno_info = f" [errno {exc.errno}]" if getattr(exc, "errno", None) else ""
            form.add_error(
                None,
                f"Connection error ({exc.__class__.__name__}{errno_info}): {exc}",
            )
        except Exception as exc:
            logger.exception("Unexpected error during registration.")
            form.add_error(
                None,
                f"Unexpected error ({exc.__class__.__name__}): {exc}",
            )
        else:
            request.session["pending_email_verification_user_id"] = user.pk
            return redirect("accounts:verify_email")

    return render(request, "accounts/register.html", {"form": form})


def verify_email(request):
    pending_user_id = request.session.get("pending_email_verification_user_id")
    if not pending_user_id:
        return redirect("accounts:register")

    user = get_object_or_404(User, pk=pending_user_id, is_active=False)
    form = EmailVerificationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            verification = (
                EmailVerificationCode.objects.select_for_update()
                .filter(user=user)
                .first()
            )
            if verification is None:
                form.add_error(None, "This verification code is no longer available. Request a new one.")
            elif verification.attempts >= VERIFICATION_MAX_ATTEMPTS:
                form.add_error(None, "Too many incorrect attempts. Request a new code.")
            elif verification.expires_at <= timezone.now():
                form.add_error(None, "This code has expired. Request a new code.")
            elif not check_password(form.cleaned_data["code"], verification.code_hash):
                verification.attempts += 1
                verification.save(update_fields=["attempts"])
                form.add_error("code", "That code is incorrect. Check your email and try again.")
            else:
                user.is_active = True
                user.save(update_fields=["is_active"])
                verification.delete()
                request.session.pop("pending_email_verification_user_id", None)
                login(request, user)
                return redirect("dashboard:index")

    return render(request, "accounts/verify_email.html", {"form": form, "email": user.email})


def request_verification_code(request):
    form = ResendVerificationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = User.objects.filter(
            email__iexact=form.cleaned_data["email"],
            is_active=False,
        ).first()
        if user:
            request.session["pending_email_verification_user_id"] = user.pk
            verification = EmailVerificationCode.objects.filter(user=user).first()
            can_resend = (
                verification is None
                or timezone.now() - verification.sent_at >= VERIFICATION_RESEND_DELAY
            )
            if can_resend:
                try:
                    issue_email_verification_code(user)
                except (OSError, SMTPException):
                    logger.exception("Could not resend an email verification code.")
        messages.success(
            request,
            "If an unverified account uses that email, check your inbox and spam folder "
            "for a verification code. If it does not arrive, check the server log.",
        )
        return redirect("accounts:request_verification_code")

    return render(request, "accounts/resend_verification.html", {"form": form})


@require_POST
def resend_verification_code(request):
    pending_user_id = request.session.get("pending_email_verification_user_id")
    if not pending_user_id:
        return redirect("accounts:register")

    user = get_object_or_404(User, pk=pending_user_id, is_active=False)
    verification = EmailVerificationCode.objects.filter(user=user).first()
    if verification:
        remaining = VERIFICATION_RESEND_DELAY - (timezone.now() - verification.sent_at)
    else:
        remaining = timedelta(0)
    if remaining > timedelta(0):
        wait_seconds = max(1, int(remaining.total_seconds()))
        messages.error(request, f"Please wait {wait_seconds} seconds before requesting another code.")
        return redirect("accounts:verify_email")

    try:
        issue_email_verification_code(user)
    except (OSError, SMTPException):
        messages.error(request, "We couldn't send a new code. Check the email configuration and try again.")
    else:
        messages.success(request, "A new verification code has been sent to your email.")
    return redirect("accounts:verify_email")


def password_reset_request(request):
    form = PasswordResetRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = User.objects.filter(
            email__iexact=form.cleaned_data["email"],
        ).first()
        if user and user.has_usable_password():
            reset_code = PasswordResetCode.objects.filter(user=user).first()
            can_resend = (
                reset_code is None
                or timezone.now() - reset_code.sent_at >= PASSWORD_RESET_RESEND_DELAY
            )
            if can_resend:
                try:
                    issue_password_reset_code(user)
                except (OSError, SMTPException):
                    logger.exception("Could not send a password reset code.")

        return redirect("accounts:password_reset_done")

    return render(request, "accounts/password_reset_form.html", {"form": form})


def password_reset_verify(request):
    form = PasswordResetOTPForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = (
                User.objects.select_for_update()
                .filter(
                    email__iexact=form.cleaned_data["email"],
                )
                .first()
            )
            reset_code = (
                PasswordResetCode.objects.select_for_update()
                .filter(user=user)
                .first()
                if user
                else None
            )

            if user is None or not user.has_usable_password() or reset_code is None:
                form.add_error(None, "The email or reset code is invalid or expired.")
            elif reset_code.attempts >= PASSWORD_RESET_MAX_ATTEMPTS:
                form.add_error(None, "Too many incorrect attempts. Request a new reset code.")
            elif reset_code.expires_at <= timezone.now():
                form.add_error(None, "The email or reset code is invalid or expired.")
            elif not check_password(form.cleaned_data["code"], reset_code.code_hash):
                reset_code.attempts += 1
                reset_code.save(update_fields=["attempts"])
                form.add_error("code", "The email or reset code is invalid or expired.")
            else:
                try:
                    validate_password(form.cleaned_data["new_password1"], user)
                except ValidationError as error:
                    form.add_error("new_password1", error)
                else:
                    user.set_password(form.cleaned_data["new_password1"])
                    user.is_active = True
                    user.save(update_fields=["password", "is_active"])
                    reset_code.delete()
                    EmailVerificationCode.objects.filter(user=user).delete()
                    return redirect("accounts:password_reset_complete")

    return render(request, "accounts/password_reset_verify.html", {"form": form})


@login_required
def profile(request):
    original_email = request.user.email
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        if user.email != original_email:
            try:
                with transaction.atomic():
                    user.is_active = False
                    user.save()
                    form.save_profile()
                    PasswordResetCode.objects.filter(user=user).delete()
                    issue_email_verification_code(user)
            except (OSError, SMTPException):
                logger.exception("Could not send an email verification code after an email change.")
                form.add_error(
                    None,
                    "We couldn't send the verification email. Your email address "
                    "was not changed; check the email configuration and try again.",
                )
            else:
                request.session.pop("pending_email_verification_user_id", None)
                logout(request)
                request.session["pending_email_verification_user_id"] = user.pk
                return redirect("accounts:verify_email")
        else:
            user.save()
            form.save_profile()
            return redirect("accounts:profile")

    return render(
        request,
        "accounts/profile.html",
        {"form": form, "profile": form.profile},
    )
