from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


TASK_GROUPS = (
    (
        "academic_task_1",
        "Academic Writing Task 1",
        "Summarize visual information by selecting and reporting its main features.",
        (
            ("academic_line_graph", "Line Graph"),
            ("academic_bar_chart", "Bar Chart"),
            ("academic_pie_chart", "Pie Chart"),
            ("academic_table", "Table"),
            ("academic_map", "Map"),
            ("academic_process", "Process Diagram"),
        ),
    ),
    (
        "general_task_1",
        "General Training Task 1",
        "Write a letter that suits the reader, purpose, and level of formality.",
        (
            ("general_formal_letter", "Formal Letter"),
            ("general_semi_formal_letter", "Semi-formal Letter"),
            ("general_informal_letter", "Informal Letter"),
        ),
    ),
    (
        "task_2",
        "Writing Task 2",
        "Present a clear response to an essay question and support it with relevant ideas.",
        (
            ("task_2_opinion", "Opinion Essay"),
            ("task_2_discussion", "Discussion Essay"),
            ("task_2_advantages_disadvantages", "Advantages and Disadvantages"),
            ("task_2_problem_solution", "Problem and Solution"),
            ("task_2_two_part_question", "Two-part Question"),
        ),
    ),
)

CATEGORY_CHOICES = tuple(
    (category, label)
    for _, _, _, categories in TASK_GROUPS
    for category, label in categories
)


class WritingPrompt(models.Model):
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES)
    title = models.CharField(max_length=160)
    prompt_text = models.TextField()
    supporting_info = models.TextField(blank=True)
    question_image = models.ImageField(
        upload_to="questions/",
        blank=True,
        help_text=(
            "Optional visual shown to students. AI evaluation reads the prompt text "
            "and supporting information, so include any relevant chart data there."
        ),
    )
    image_alt_text = models.CharField(
        max_length=180,
        blank=True,
        help_text="Brief description of the uploaded image for accessibility.",
    )
    model_answer = models.TextField(
        blank=True,
        help_text="An original Band 9-style sample response for study, not an official score.",
    )
    vocabulary_explanations = models.JSONField(
        blank=True,
        default=list,
        help_text="List of objects with word, meaning, and example keys.",
    )
    sentence_structures = models.JSONField(
        blank=True,
        default=list,
        help_text="List of objects with pattern, example, and explanation keys.",
    )
    time_limit_minutes = models.PositiveSmallIntegerField(default=20)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("category", "title")

    def __str__(self):
        return self.title


class WritingResponse(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="writing_responses",
    )
    prompt = models.ForeignKey(
        WritingPrompt,
        on_delete=models.CASCADE,
        related_name="responses",
    )
    response_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-updated_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("user", "prompt"),
                name="unique_user_writing_response_per_prompt",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.prompt}"


class WritingPracticeSubmission(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="writing_practice_submissions",
    )
    prompt = models.ForeignKey(
        WritingPrompt,
        on_delete=models.CASCADE,
        related_name="practice_submissions",
    )
    response_text = models.TextField()
    submitted_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ("-submitted_at",)
        indexes = [
            models.Index(
                fields=("user", "-submitted_at"),
                name="practice_sub_user_date_idx",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.prompt} at {self.submitted_at:%Y-%m-%d %H:%M}"


class WritingExamAttempt(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="writing_exam_attempts",
    )
    task1_prompt = models.ForeignKey(
        WritingPrompt,
        on_delete=models.PROTECT,
        related_name="task1_exam_attempts",
    )
    task2_prompt = models.ForeignKey(
        WritingPrompt,
        on_delete=models.PROTECT,
        related_name="task2_exam_attempts",
    )
    task1_response = models.TextField(blank=True)
    task2_response = models.TextField(blank=True)
    started_at = models.DateTimeField(default=timezone.now)
    submitted_at = models.DateTimeField(null=True, blank=True)
    auto_submitted = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-started_at",)

    def __str__(self):
        return f"IELTS Writing Test for {self.user} at {self.started_at:%Y-%m-%d %H:%M}"

    @property
    def deadline_at(self):
        return self.started_at + timedelta(minutes=60)

    @property
    def task1_word_count(self):
        return len(self.task1_response.split())

    @property
    def task2_word_count(self):
        return len(self.task2_response.split())

    @property
    def total_word_count(self):
        return self.task1_word_count + self.task2_word_count