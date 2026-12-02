from django import forms

from practice.models import WritingPrompt


class WritingEvaluationForm(forms.Form):
    prompt = forms.ModelChoiceField(
        queryset=WritingPrompt.objects.none(),
        label="IELTS writing prompt",
        empty_label="Choose the prompt you answered",
        widget=forms.Select(attrs={"class": "evaluation-select"}),
    )
    response_text = forms.CharField(
        strip=True,
        max_length=12000,
        label="Your response",
        widget=forms.Textarea(
            attrs={
                "rows": 14,
                "maxlength": 12000,
                "placeholder": "Paste or write your answer here...",
                "class": "writing-editor",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["prompt"].queryset = WritingPrompt.objects.filter(is_active=True)
        self.fields["prompt"].label_from_instance = (
            lambda prompt: f"{prompt.get_category_display()} · {prompt.title}"
        )
