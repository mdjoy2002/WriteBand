from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class ActivityType(models.TextChoices):
    WRITING = "writing", "Writing practice"
    EVALUATION = "evaluation", "AI evaluation"
    GRAMMAR = "grammar", "Grammar practice"
    CHALLENGE = "challenge", "Daily challenge"
    EXAM = "exam", "Full writing test"
    VOCABULARY = "vocabulary", "Vocabulary study"


BADGE_CHOICES = (
    ("first_evaluation", "First evaluation"),
    ("five_evaluations", "Five evaluations"),
    ("first_challenge", "First daily challenge"),
    ("seven_day_streak", "Seven-day streak"),
    ("ten_vocabulary", "Ten vocabulary entries"),
    ("ten_grammar", "Ten grammar exercises"),
    ("ten_favorites", "Ten favorite questions"),
    ("seven_study_days", "Seven study days"),
)


class FavoriteQuestion(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorite_questions",
    )
    prompt = models.ForeignKey(
        "practice.WritingPrompt",
        on_delete=models.CASCADE,
        related_name="favorites",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("user", "prompt"),
                name="unique_user_favorite_prompt",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.prompt}"


class VocabularyEntry(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vocabulary_entries",
    )
    source_prompt = models.ForeignKey(
        "practice.WritingPrompt",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="saved_vocabulary",
    )
    word = models.CharField(max_length=100)
    meaning = models.CharField(max_length=300)
    example = models.CharField(max_length=500, blank=True)
    is_learned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("user", "word"),
                name="unique_user_vocabulary_word",
            )
        ]

    def __str__(self):
        return f"{self.word} ({self.user})"


class BengaliDictionaryEntry(models.Model):
    class Source(models.TextChoices):
        BENGALI_DICTIONARY = "bengali_dictionary", "BengaliDictionary"
        SHOBDO = "shobdo", "ProjectShobdo"

    source = models.CharField(
        max_length=20,
        choices=Source.choices,
        default=Source.BENGALI_DICTIONARY,
        db_index=True,
    )
    english_word = models.CharField(max_length=400, blank=True)
    bengali_meaning = models.CharField(max_length=300)
    pronunciation = models.CharField(max_length=100, blank=True)
    part_of_speech = models.CharField(max_length=30, blank=True)
    definitions = models.TextField(blank=True)
    examples = models.JSONField(default=list, blank=True)
    etymology_source = models.CharField(max_length=100, blank=True)
    etymology_derivation = models.TextField(blank=True)

    class Meta:
        ordering = ("english_word", "bengali_meaning")
        constraints = [
            models.UniqueConstraint(
                fields=("source", "english_word", "bengali_meaning"),
                name="unique_dictionary_source_translation",
            )
        ]
        indexes = [
            models.Index(fields=("english_word",), name="dictionary_english_idx"),
            models.Index(fields=("bengali_meaning",), name="dictionary_bengali_idx"),
        ]

    def __str__(self):
        return f"{self.english_word} - {self.bengali_meaning}"


class GrammarTopic(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=110, unique=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("sort_order", "name")

    def __str__(self):
        return self.name


class GrammarRule(models.Model):
    topic = models.ForeignKey(
        GrammarTopic,
        on_delete=models.CASCADE,
        related_name="rules",
    )
    title = models.CharField(max_length=160)
    explanation = models.TextField()
    example = models.CharField(max_length=500)
    common_mistake = models.CharField(max_length=500, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("topic__sort_order", "topic__name", "pk")

    def __str__(self):
        return f"{self.topic}: {self.title}"


class GrammarQuestion(models.Model):
    class Category(models.TextChoices):
        GRAMMAR = "grammar", "Grammar"
        VOCABULARY = "vocabulary", "Vocabulary"
        SENTENCE_STRUCTURE = "sentence_structure", "Sentence structure"

    class Difficulty(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    category = models.CharField(
        max_length=24,
        choices=Category.choices,
        default=Category.GRAMMAR,
    )
    topic = models.ForeignKey(
        GrammarTopic,
        on_delete=models.SET_NULL,
        related_name="questions",
        null=True,
        blank=True,
    )
    difficulty = models.CharField(
        max_length=16,
        choices=Difficulty.choices,
        default=Difficulty.INTERMEDIATE,
    )
    question_text = models.TextField()
    options = models.JSONField(
        default=list,
        help_text="List of answer choices. Provide 2-6 distinct options.",
    )
    correct_answer = models.CharField(max_length=250)
    explanation = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("category", "difficulty", "pk")

    def clean(self):
        super().clean()
        errors = {}
        if (
            not isinstance(self.options, list)
            or not 2 <= len(self.options) <= 6
            or any(not isinstance(option, str) or not option.strip() for option in self.options)
            or len({option.strip() for option in self.options}) != len(self.options)
        ):
            errors["options"] = "Enter 2-6 distinct, non-empty answer choices."
        elif self.correct_answer not in self.options:
            errors["correct_answer"] = "The correct answer must match one of the choices."
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return self.question_text[:80]


class GrammarAttempt(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="grammar_attempts",
    )
    question = models.ForeignKey(
        GrammarQuestion,
        on_delete=models.PROTECT,
        related_name="attempts",
    )
    selected_answer = models.CharField(max_length=250)
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [
            models.Index(
                fields=("user", "-created_at"),
                name="grammar_user_date_idx",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.question}"


class DailyChallengeCompletion(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="daily_challenge_completions",
    )
    prompt = models.ForeignKey(
        "practice.WritingPrompt",
        on_delete=models.PROTECT,
        related_name="daily_challenge_completions",
    )
    challenge_date = models.DateField(default=timezone.localdate)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-challenge_date",)
        constraints = [
            models.UniqueConstraint(
                fields=("user", "challenge_date"),
                name="unique_user_daily_challenge",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.challenge_date}"


class StudyActivity(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="study_activities",
    )
    activity_type = models.CharField(max_length=16, choices=ActivityType.choices)
    activity_date = models.DateField(default=timezone.localdate)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [
            models.Index(
                fields=("user", "activity_date"),
                name="study_user_day_idx",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.get_activity_type_display()} - {self.activity_date}"


class DailyStudyGoal(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="daily_study_goals",
    )
    goal_date = models.DateField(default=timezone.localdate)
    target_activities = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )

    class Meta:
        ordering = ("-goal_date",)
        constraints = [
            models.UniqueConstraint(
                fields=("user", "goal_date"),
                name="unique_user_daily_study_goal",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.goal_date}: {self.target_activities}"


class UserAchievement(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="achievements",
    )
    badge_code = models.CharField(max_length=32, choices=BADGE_CHOICES)
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-earned_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("user", "badge_code"),
                name="unique_user_achievement",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.get_badge_code_display()}"
