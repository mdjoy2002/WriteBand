from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class ReadingQuestionType(models.TextChoices):
    MULTIPLE_CHOICE = "multiple_choice", "Multiple choice"
    TRUE_FALSE_NOT_GIVEN = "true_false_not_given", "True / False / Not Given"
    YES_NO_NOT_GIVEN = "yes_no_not_given", "Yes / No / Not Given"
    MATCHING_HEADINGS = "matching_headings", "Matching headings"
    MATCHING_INFORMATION = "matching_information", "Matching information"
    MATCHING_FEATURES = "matching_features", "Matching features"
    MATCHING_SENTENCE_ENDINGS = "matching_sentence_endings", "Matching sentence endings"
    SENTENCE_COMPLETION = "sentence_completion", "Sentence completion"
    SUMMARY_COMPLETION = "summary_completion", "Summary completion"
    NOTE_COMPLETION = "note_completion", "Note completion"
    TABLE_COMPLETION = "table_completion", "Table completion"
    FLOW_CHART_COMPLETION = "flow_chart_completion", "Flow-chart completion"
    DIAGRAM_LABEL_COMPLETION = "diagram_label_completion", "Diagram label completion"
    SHORT_ANSWER = "short_answer", "Short answer"


OPTION_QUESTION_TYPES = {
    ReadingQuestionType.MULTIPLE_CHOICE,
    ReadingQuestionType.MATCHING_HEADINGS,
    ReadingQuestionType.MATCHING_INFORMATION,
    ReadingQuestionType.MATCHING_FEATURES,
    ReadingQuestionType.MATCHING_SENTENCE_ENDINGS,
}

MATCHING_QUESTION_TYPES = OPTION_QUESTION_TYPES - {
    ReadingQuestionType.MULTIPLE_CHOICE,
}

COMPLETION_QUESTION_TYPES = {
    ReadingQuestionType.SENTENCE_COMPLETION,
    ReadingQuestionType.SUMMARY_COMPLETION,
    ReadingQuestionType.NOTE_COMPLETION,
    ReadingQuestionType.TABLE_COMPLETION,
    ReadingQuestionType.FLOW_CHART_COMPLETION,
    ReadingQuestionType.DIAGRAM_LABEL_COMPLETION,
    ReadingQuestionType.SHORT_ANSWER,
}

FIXED_CHOICE_QUESTION_TYPES = {
    ReadingQuestionType.TRUE_FALSE_NOT_GIVEN,
    ReadingQuestionType.YES_NO_NOT_GIVEN,
}

FIXED_CHOICES = {
    ReadingQuestionType.TRUE_FALSE_NOT_GIVEN: ("True", "False", "Not Given"),
    ReadingQuestionType.YES_NO_NOT_GIVEN: ("Yes", "No", "Not Given"),
}


class ReadingTest(models.Model):
    class TestType(models.TextChoices):
        ACADEMIC = "academic", "Academic"
        GENERAL_TRAINING = "general_training", "General Training"

    class Format(models.TextChoices):
        FULL = "full", "Full 40-question test"
        PRACTICE = "practice", "Practice test"

    FULL_TEST_DURATION_MINUTES = 60

    test_type = models.CharField(max_length=20, choices=TestType.choices)
    test_format = models.CharField(
        max_length=12,
        choices=Format.choices,
        default=Format.FULL,
    )
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveSmallIntegerField(
        default=60,
        validators=[MinValueValidator(1), MaxValueValidator(180)],
    )
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("test_type", "title")
        indexes = [
            models.Index(
                fields=("test_type", "is_published"),
                name="reading_test_type_pub_idx",
            )
        ]

    def __str__(self):
        return f"{self.get_test_type_display()} - {self.title}"

    @property
    def section_label(self):
        return "Passage" if self.test_type == self.TestType.ACADEMIC else "Section"

    def clean(self):
        super().clean()
        if not self.is_published or not self.pk:
            return

        passages = list(self.passages.order_by("section_number"))
        questions = list(
            ReadingQuestion.objects.filter(test=self)
            .select_related("passage")
            .prefetch_related("options")
            .order_by("question_number")
        )
        errors = {}
        if self.test_format == self.Format.FULL:
            if self.duration_minutes != self.FULL_TEST_DURATION_MINUTES:
                errors["duration_minutes"] = "A full IELTS Reading test must last exactly 60 minutes."
            if len(passages) != 3:
                errors["is_published"] = "A full Reading test must contain exactly 3 passages or sections."
            elif [passage.section_number for passage in passages] != [1, 2, 3]:
                errors["is_published"] = "Full test passages or sections must be numbered 1, 2, and 3."
            if len(questions) != 40:
                errors["is_published"] = "A full Reading test must contain exactly 40 questions."
            if [question.question_number for question in questions] != list(range(1, 41)):
                errors["is_published"] = "Full test question numbers must run consecutively from 1 to 40."
        elif not questions:
            errors["is_published"] = "Add at least one question before publishing a practice test."

        passage_ids = {passage.pk for passage in passages}
        for question in questions:
            if question.passage_id not in passage_ids:
                errors["is_published"] = (
                    f"Question {question.question_number} must belong to a passage or section in this test."
                )
                break
            if not isinstance(question.correct_answers, list) or not question.correct_answers:
                errors["is_published"] = (
                    f"Question {question.question_number} needs at least one correct answer."
                )
                break
            if question.question_type in OPTION_QUESTION_TYPES:
                options = list(question.options.all())
                option_values = {option.label for option in options}
                if len(options) < 2:
                    errors["is_published"] = (
                        f"Question {question.question_number} needs at least two answer options."
                    )
                    break
                if not set(question.correct_answers).issubset(option_values):
                    errors["is_published"] = (
                        f"Question {question.question_number} has a correct answer "
                        "that is not one of its option labels."
                    )
                    break
                if (
                    question.question_type == ReadingQuestionType.MULTIPLE_CHOICE
                    and not question.allow_multiple_answers
                    and len(question.correct_answers) != 1
                ):
                    errors["is_published"] = (
                        f"Question {question.question_number} must have exactly one correct "
                        "option unless multiple answers are enabled."
                    )
                    break
            if question.question_type in FIXED_CHOICE_QUESTION_TYPES and not set(
                question.correct_answers
            ).issubset(FIXED_CHOICES[question.question_type]):
                errors["is_published"] = (
                    f"Question {question.question_number} has an invalid fixed-choice answer."
                )
                break

        if errors:
            raise ValidationError(errors)


class ReadingPassage(models.Model):
    test = models.ForeignKey(
        ReadingTest,
        on_delete=models.CASCADE,
        related_name="passages",
    )
    section_number = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(99)]
    )
    title = models.CharField(max_length=180)
    body = models.TextField()
    instructions = models.TextField(blank=True)

    class Meta:
        ordering = ("section_number", "pk")
        constraints = [
            models.UniqueConstraint(
                fields=("test", "section_number"),
                name="unique_reading_section_per_test",
            )
        ]

    def __str__(self):
        label = "Passage" if self.test.test_type == ReadingTest.TestType.ACADEMIC else "Section"
        return f"{label} {self.section_number}: {self.title}"


class ReadingQuestion(models.Model):
    test = models.ForeignKey(
        ReadingTest,
        on_delete=models.CASCADE,
        related_name="questions",
    )
    passage = models.ForeignKey(
        ReadingPassage,
        on_delete=models.CASCADE,
        related_name="questions",
    )
    question_number = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40)]
    )
    question_type = models.CharField(
        max_length=32,
        choices=ReadingQuestionType.choices,
    )
    question_text = models.TextField()
    correct_answers = models.JSONField(
        default=list,
        help_text=(
            "JSON list of accepted answers. For option questions use the option label, "
            'for example ["B"]; for text answers include accepted spelling variants.'
        ),
    )
    explanation = models.TextField(blank=True)
    word_limit = models.PositiveSmallIntegerField(
        default=3,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        help_text="Maximum words accepted for completion and short-answer responses.",
    )
    allow_multiple_answers = models.BooleanField(
        default=False,
        help_text="For multiple choice only, require every correct option to be selected.",
    )
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("question_number", "sort_order", "pk")
        constraints = [
            models.UniqueConstraint(
                fields=("test", "question_number"),
                name="unique_reading_question_number",
            )
        ]
        indexes = [
            models.Index(
                fields=("test", "question_type"),
                name="reading_test_qtype_idx",
            )
        ]

    def __str__(self):
        return f"Question {self.question_number}: {self.get_question_type_display()}"

    @property
    def uses_answer_options(self):
        return self.question_type in OPTION_QUESTION_TYPES

    @property
    def is_matching_question(self):
        return self.question_type in MATCHING_QUESTION_TYPES

    @property
    def input_kind(self):
        if self.question_type == ReadingQuestionType.MULTIPLE_CHOICE:
            return "checkbox" if self.allow_multiple_answers else "radio"
        if self.question_type in FIXED_CHOICE_QUESTION_TYPES:
            return "radio"
        if self.question_type in MATCHING_QUESTION_TYPES:
            return "select"
        return "text"

    def clean(self):
        super().clean()
        if self.test_id and self.passage_id and self.passage.test_id != self.test_id:
            raise ValidationError({"passage": "Choose a passage or section from this test."})
        if self.allow_multiple_answers and self.question_type != ReadingQuestionType.MULTIPLE_CHOICE:
            raise ValidationError(
                {"allow_multiple_answers": "Only multiple-choice questions support multiple answers."}
            )
        if not isinstance(self.correct_answers, list) or any(
            not isinstance(answer, str) or not answer.strip()
            for answer in self.correct_answers
        ):
            raise ValidationError(
                {"correct_answers": "Enter a JSON list containing one or more non-empty answer strings."}
            )


class ReadingAnswerOption(models.Model):
    question = models.ForeignKey(
        ReadingQuestion,
        on_delete=models.CASCADE,
        related_name="options",
    )
    label = models.CharField(max_length=20)
    text = models.CharField(max_length=500)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("sort_order", "pk")
        constraints = [
            models.UniqueConstraint(
                fields=("question", "label"),
                name="unique_reading_option_label",
            )
        ]

    def __str__(self):
        return f"{self.label}. {self.text}"


class ReadingBandConversion(models.Model):
    class TestType(models.TextChoices):
        ACADEMIC = ReadingTest.TestType.ACADEMIC, "Academic"
        GENERAL_TRAINING = ReadingTest.TestType.GENERAL_TRAINING, "General Training"

    test_type = models.CharField(max_length=20, choices=TestType.choices)
    raw_score_min = models.PositiveSmallIntegerField(
        validators=[MaxValueValidator(40)]
    )
    raw_score_max = models.PositiveSmallIntegerField(
        validators=[MaxValueValidator(40)]
    )
    band_score = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        validators=[MinValueValidator(1), MaxValueValidator(9)],
    )
    note = models.CharField(
        max_length=180,
        blank=True,
        help_text="Optional source/version note; bands can vary between test versions.",
    )

    class Meta:
        ordering = ("test_type", "raw_score_min")
        constraints = [
            models.UniqueConstraint(
                fields=("test_type", "raw_score_min"),
                name="unique_reading_band_range_start",
            ),
            models.CheckConstraint(
                condition=models.Q(raw_score_min__lte=models.F("raw_score_max")),
                name="reading_band_range_order",
            ),
        ]

    def __str__(self):
        return (
            f"{self.get_test_type_display()}: {self.raw_score_min}-{self.raw_score_max} "
            f"= Band {self.band_score}"
        )

    def clean(self):
        super().clean()
        if self.raw_score_min > self.raw_score_max:
            raise ValidationError({"raw_score_max": "The maximum raw score must not be below the minimum."})
        if not self.test_type or self.raw_score_min is None or self.raw_score_max is None:
            return
        overlapping = ReadingBandConversion.objects.filter(
            test_type=self.test_type,
            raw_score_min__lte=self.raw_score_max,
            raw_score_max__gte=self.raw_score_min,
        )
        if self.pk:
            overlapping = overlapping.exclude(pk=self.pk)
        if overlapping.exists():
            raise ValidationError("Raw-score ranges for the same test type must not overlap.")


class ReadingAttempt(models.Model):
    class Scope(models.TextChoices):
        FULL = "full", "Full test"
        PASSAGE = "passage", "Single passage or section"
        QUESTION_TYPE = "question_type", "Question type practice"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reading_attempts",
    )
    test = models.ForeignKey(
        ReadingTest,
        on_delete=models.PROTECT,
        related_name="attempts",
    )
    scope = models.CharField(max_length=16, choices=Scope.choices)
    selected_passage = models.ForeignKey(
        ReadingPassage,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="practice_attempts",
    )
    selected_question_type = models.CharField(
        max_length=32,
        choices=ReadingQuestionType.choices,
        blank=True,
    )
    duration_minutes = models.PositiveSmallIntegerField()
    question_snapshot = models.JSONField(default=dict)
    started_at = models.DateTimeField(default=timezone.now)
    submitted_at = models.DateTimeField(null=True, blank=True)
    auto_submitted = models.BooleanField(default=False)
    correct_count = models.PositiveSmallIntegerField(default=0)
    incorrect_count = models.PositiveSmallIntegerField(default=0)
    unanswered_count = models.PositiveSmallIntegerField(default=0)
    estimated_band = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        null=True,
        blank=True,
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-started_at",)
        indexes = [
            models.Index(
                fields=("user", "-started_at"),
                name="reading_user_started_idx",
            ),
            models.Index(
                fields=("user", "submitted_at"),
                name="reading_user_submitted_idx",
            ),
        ]

    def __str__(self):
        return f"{self.user} - {self.test.title} ({self.started_at:%Y-%m-%d %H:%M})"

    @property
    def deadline_at(self):
        return self.started_at + timedelta(minutes=self.duration_minutes)

    @property
    def total_questions(self):
        return len(self.question_snapshot.get("questions", []))

    @property
    def time_taken_seconds(self):
        end_time = self.submitted_at or timezone.now()
        return max(0, min(int((end_time - self.started_at).total_seconds()), self.duration_minutes * 60))


class ReadingStudentAnswer(models.Model):
    attempt = models.ForeignKey(
        ReadingAttempt,
        on_delete=models.CASCADE,
        related_name="student_answers",
    )
    question = models.ForeignKey(
        ReadingQuestion,
        on_delete=models.PROTECT,
        related_name="student_answers",
    )
    answer = models.JSONField(default=list)
    is_correct = models.BooleanField(null=True, blank=True)
    saved_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("question__question_number",)
        constraints = [
            models.UniqueConstraint(
                fields=("attempt", "question"),
                name="unique_reading_student_answer",
            )
        ]
        indexes = [
            models.Index(fields=("attempt", "is_correct"), name="reading_answer_score_idx")
        ]

    def __str__(self):
        return f"{self.attempt} - Q{self.question.question_number}"


class ReadingAIFeature(models.TextChoices):
    PASSAGE_EXPLANATION = "passage_explanation", "Passage explanation"
    VOCABULARY = "vocabulary", "Vocabulary assistant"
    ANSWER_EXPLANATION = "answer_explanation", "Answer explanation"
    TUTOR = "tutor", "Reading tutor"
    PARAPHRASE = "paraphrase", "Paraphrase finder"
    WEAKNESS = "weakness", "Weakness analysis"
    QUESTION_GENERATION = "question_generation", "Admin question generation"


class ReadingAIInteraction(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reading_ai_interactions",
    )
    attempt = models.ForeignKey(
        ReadingAttempt,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_interactions",
    )
    feature = models.CharField(max_length=32, choices=ReadingAIFeature.choices)
    request_hash = models.CharField(max_length=64)
    provider = models.CharField(max_length=20)
    response = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("user", "feature", "request_hash"),
                name="unique_reading_ai_user_request",
            )
        ]
        indexes = [
            models.Index(
                fields=("user", "feature", "-created_at"),
                name="reading_ai_user_feature_idx",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.get_feature_display()} ({self.created_at:%Y-%m-%d})"


class SavedVocabulary(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reading_vocabulary",
    )
    word = models.CharField(max_length=100)
    normalized_word = models.CharField(max_length=100)
    meaning_bn = models.TextField()
    definition = models.TextField()
    synonyms = models.JSONField(default=list)
    antonyms = models.JSONField(default=list)
    part_of_speech = models.CharField(max_length=50)
    example_sentence = models.TextField()
    pronunciation = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("user", "normalized_word"),
                name="unique_reading_saved_word_per_user",
            )
        ]
        indexes = [
            models.Index(
                fields=("user", "normalized_word"),
                name="reading_vocab_user_word_idx",
            )
        ]

    def __str__(self):
        return f"{self.word} ({self.user})"
