from django import forms

from .models import WritingResponse


class WritingResponseForm(forms.ModelForm):
    response_text = forms.CharField(
        strip=True,
        widget=forms.Textarea(
            attrs={
                "rows": 15,
                "placeholder": "Start writing your response here...",
                "class": "writing-editor",
            }
        ),
    )

    class Meta:
        model = WritingResponse
        fields = ("response_text",)