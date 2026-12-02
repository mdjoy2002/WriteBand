from django import forms


class TutorMessageForm(forms.Form):
    message = forms.CharField(
        strip=True,
        max_length=2000,
        label="Your question",
        widget=forms.Textarea(
            attrs={
                "rows": 3,
                "maxlength": 2000,
                "placeholder": "Ask about your feedback, grammar, vocabulary, or IELTS writing...",
                "class": "chatbot-input",
                "data-tutor-message": "",
            }
        ),
    )

