from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.validators import RegexValidator
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import UserProfile


class UsernameOrEmailAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        label="Username or email",
        max_length=254,
        widget=forms.TextInput(
            attrs={
                "autofocus": True,
                "autocomplete": "username",
                "placeholder": "Username or email",
            }
        ),
    )

    def clean(self):
        identifier = self.cleaned_data.get("username")
        if identifier and "@" in identifier:
            matches = list(User.objects.filter(email__iexact=identifier)[:2])
            if len(matches) == 1:
                self.cleaned_data["username"] = matches[0].get_username()
        return super().clean()


class RegistrationForm(UserCreationForm):
    email = forms.EmailField()

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class ProfileForm(forms.ModelForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        profile = getattr(self.instance, "writeband_profile", None)
        if profile is None and self.instance.pk:
            profile = UserProfile.objects.filter(user=self.instance).first()
        self.profile = profile
        self.fields["bio"] = forms.CharField(
            label="About me",
            required=False,
            max_length=500,
            widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Tell us a little about your learning goals."}),
        )
        self.fields["phone"] = forms.CharField(
            label="Phone number",
            required=False,
            max_length=30,
            widget=forms.TextInput(attrs={"autocomplete": "tel", "placeholder": "Optional"}),
        )
        self.fields["location"] = forms.CharField(
            label="City or country",
            required=False,
            max_length=100,
            widget=forms.TextInput(attrs={"autocomplete": "country-name", "placeholder": "e.g. Dhaka, Bangladesh"}),
        )
        self.fields["target_band"] = forms.ChoiceField(
            label="IELTS target band",
            required=False,
            choices=[("", "Choose a target band")]
            + [(str(band / 10), f"{band / 10:.1f}") for band in range(10, 91, 5)],
        )
        self.fields["picture"] = forms.ImageField(
            label="Profile photo",
            required=False,
            help_text="JPG, PNG, or another supported image format. Maximum size: 5 MB.",
            widget=forms.ClearableFileInput(attrs={"accept": "image/*"}),
        )
        if profile:
            for name in ("bio", "phone", "location", "target_band", "picture"):
                self.initial[name] = getattr(profile, name)
        self.order_fields(
            ["username", "first_name", "last_name", "email", "phone", "location", "target_band", "bio", "picture"]
        )

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_picture(self):
        picture = self.cleaned_data.get("picture")
        if picture and picture.size > 5 * 1024 * 1024:
            raise forms.ValidationError("The profile photo must be 5 MB or smaller.")
        return picture

    def clean_target_band(self):
        return self.cleaned_data["target_band"] or None

    def save_profile(self):
        profile, _ = UserProfile.objects.get_or_create(user=self.instance)
        for field in ("bio", "phone", "location", "target_band", "picture"):
            if field in self.cleaned_data:
                setattr(profile, field, self.cleaned_data[field])
        profile.save()
        self.profile = profile
        return profile


class EmailVerificationForm(forms.Form):
    code = forms.CharField(
        label="6-digit verification code",
        min_length=6,
        max_length=6,
        strip=True,
        validators=[
            RegexValidator(
                regex=r"\A\d{6}\Z",
                message="Enter the 6-digit code from your email.",
            )
        ],
    )


class ResendVerificationForm(forms.Form):
    email = forms.EmailField()


class PasswordResetRequestForm(forms.Form):
    email = forms.EmailField()


class PasswordResetOTPForm(forms.Form):
    email = forms.EmailField()
    code = forms.CharField(
        label="6-digit reset code",
        min_length=6,
        max_length=6,
        strip=True,
        validators=[
            RegexValidator(
                regex=r"\A\d{6}\Z",
                message="Enter the 6-digit code from your email.",
            )
        ],
    )
    new_password1 = forms.CharField(
        label="New password",
        strip=False,
        widget=forms.PasswordInput,
    )
    new_password2 = forms.CharField(
        label="Confirm new password",
        strip=False,
        widget=forms.PasswordInput,
    )

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("new_password1")
        password2 = cleaned_data.get("new_password2")
        if password1 and password2 and password1 != password2:
            self.add_error("new_password2", "The two password fields did not match.")
        return cleaned_data