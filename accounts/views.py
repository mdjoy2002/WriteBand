from datetime import timedelta
import logging

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView
from django.db import transaction
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.utils import timezone

from .backends import EmailDeliveryError
from .forms import (
    ProfileForm,
    PasswordResetOTPForm,
    PasswordResetRequestForm,
    RegistrationForm,
)
from .models import EmailVerificationCode, PasswordResetCode
from .services import issue_password_reset_code, send_login_notification_email


PASSWORD_RESET_MAX_ATTEMPTS = 5
PASSWORD_RESET_RESEND_DELAY = timedelta(seconds=60)
logger = logging.getLogger(__name__)


class LoginNotificationView(LoginView):
    def form_valid(self, form):
        user = form.get_user()
        response = super().form_valid(form)
        try:
            send_login_notification_email(self.request, user)
        except EmailDeliveryError:
            logger.exception(
                "Could not send login notification (user_id=%s)",
                user.pk,
            )
        return response


def index(request):
    if request.user.is_authenticated:
        return redirect("dashboard:index")
    return redirect("accounts:login")

def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard:index")

    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = form.save(commit=False)
            user.is_active = True
            user.save()
        login(request, user)
        return redirect("dashboard:index")

    return render(request, "accounts/register.html", {"form": form})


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
                except EmailDeliveryError:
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
        email_changed = user.email != original_email
        with transaction.atomic():
            user.save()
            form.save_profile()
            if email_changed:
                PasswordResetCode.objects.filter(user=user).delete()
                EmailVerificationCode.objects.filter(user=user).delete()
        return redirect("accounts:profile")

    return render(
        request,
        "accounts/profile.html",
        {"form": form, "profile": form.profile},
    )
