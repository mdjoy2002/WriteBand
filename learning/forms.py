from django import forms
from django.db.models import Count, Q

from .models import (
    BengaliDictionaryEntry,
    GrammarQuestion,
    GrammarTopic,
    VocabularyEntry,
)


DICTIONARY_PRACTICE_DIRECTIONS = (
    ("english_to_bengali", "English → বাংলা"),
    ("bengali_to_english", "বাংলা → English"),
)
DICTIONARY_TEST_DIRECTIONS = (
    ("mixed", "Mixed directions"),
    *DICTIONARY_PRACTICE_DIRECTIONS,
)


class VocabularyEntryForm(forms.ModelForm):
    class Meta:
        model = VocabularyEntry
        fields = ("word", "meaning", "example")

    def __init__(self, *args, user, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_word(self):
        word = self.cleaned_data["word"].strip()
        entries = VocabularyEntry.objects.filter(user=self.user, word__iexact=word)
        if self.instance.pk:
            entries = entries.exclude(pk=self.instance.pk)
        if entries.exists():
            raise forms.ValidationError("This word is already in your vocabulary list.")
        return word


class DailyStudyGoalForm(forms.Form):
    target_activities = forms.IntegerField(
        label="Activities to complete today",
        min_value=1,
        max_value=10,
        initial=1,
        widget=forms.NumberInput(attrs={"min": 1, "max": 10}),
    )


class DictionaryPracticeAnswerForm(forms.Form):
    direction = forms.ChoiceField(
        choices=DICTIONARY_PRACTICE_DIRECTIONS,
        widget=forms.HiddenInput,
    )
    entry = forms.ModelChoiceField(
        queryset=BengaliDictionaryEntry.objects.all(),
        widget=forms.HiddenInput,
    )
    answer = forms.CharField(
        label="Your answer",
        max_length=400,
        widget=forms.TextInput(
            attrs={
                "autocomplete": "off",
                "placeholder": "Type your translation",
            }
        ),
    )


class OwnVocabularyAnswerForm(forms.Form):
    question_index = forms.IntegerField(
        min_value=0,
        widget=forms.HiddenInput,
    )
    direction = forms.ChoiceField(
        choices=DICTIONARY_PRACTICE_DIRECTIONS,
        widget=forms.HiddenInput,
    )
    entry = forms.IntegerField(
        min_value=1,
        widget=forms.HiddenInput,
    )
    answer = forms.CharField(
        label="Your answer",
        max_length=400,
        widget=forms.TextInput(
            attrs={
                "autocomplete": "off",
                "placeholder": "Type your translation",
            }
        ),
    )


class DictionaryTestSetupForm(forms.Form):
    direction = forms.ChoiceField(
        choices=DICTIONARY_TEST_DIRECTIONS,
        initial="mixed",
    )
    question_count = forms.IntegerField(
        label="Number of exercises",
        min_value=1,
        max_value=100,
        initial=10,
        widget=forms.NumberInput(attrs={"min": 1, "max": 100}),
    )


class GrammarTopicChoiceField(forms.ModelMultipleChoiceField):
    def label_from_instance(self, topic):
        return f"{topic.name} ({topic.active_question_count} exercises)"


class GrammarTestSetupForm(forms.Form):
    topics = GrammarTopicChoiceField(
        queryset=GrammarTopic.objects.none(),
        widget=forms.CheckboxSelectMultiple,
        label="Choose grammar topics",
    )
    question_count = forms.IntegerField(
        label="Number of exercises",
        min_value=1,
        max_value=100,
        initial=10,
        widget=forms.NumberInput(attrs={"min": 1, "max": 100}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["topics"].queryset = (
            GrammarTopic.objects.filter(is_active=True)
            .annotate(
                active_question_count=Count(
                    "questions",
                    filter=Q(questions__is_active=True),
                )
            )
            .order_by("sort_order", "name")
        )

    def clean(self):
        cleaned_data = super().clean()
        topics = cleaned_data.get("topics")
        question_count = cleaned_data.get("question_count")
        if topics and question_count:
            available_count = GrammarQuestion.objects.filter(
                topic__in=topics,
                is_active=True,
            ).count()
            if question_count > available_count:
                self.add_error(
                    "question_count",
                    f"Only {available_count} active exercises are available "
                    "for the selected topics.",
                )
        return cleaned_data
