from django.contrib import admin

from .models import (
    WritingExamAttempt,
    WritingPracticeSubmission,
    WritingPrompt,
    WritingResponse,
)


@admin.register(WritingPrompt)
class WritingPromptAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "has_question_image",
        "time_limit_minutes",
        "is_active",
    )
    list_filter = ("category", "is_active")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "prompt_text")
    list_per_page = 50
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "title",
                    "slug",
                    "category",
                    "prompt_text",
                    "supporting_info",
                    "question_image",
                    "image_alt_text",
                    "time_limit_minutes",
                    "is_active",
                )
            },
        ),
        (
            "Model answer study materials",
            {
                "fields": (
                    "model_answer",
                    "vocabulary_explanations",
                    "sentence_structures",
                )
            },
        ),
    )

    @admin.display(boolean=True, description="Has visual")
    def has_question_image(self, obj):
        return bool(obj.question_image or obj.default_question_visual)


@admin.register(WritingResponse)
class WritingResponseAdmin(admin.ModelAdmin):
    list_display = ("user", "prompt", "updated_at")
    list_filter = ("prompt__category",)
    search_fields = ("user__username", "user__email", "prompt__title")
    readonly_fields = ("user", "prompt", "response_text", "created_at", "updated_at")
    list_select_related = ("user", "prompt")
    date_hierarchy = "updated_at"
    list_per_page = 50

    def has_add_permission(self, request):
        return False


@admin.register(WritingPracticeSubmission)
class WritingPracticeSubmissionAdmin(admin.ModelAdmin):
    list_display = ("user", "prompt", "submitted_at")
    list_filter = ("prompt__category",)
    search_fields = ("user__username", "user__email", "prompt__title")
    readonly_fields = ("user", "prompt", "response_text", "submitted_at")
    list_select_related = ("user", "prompt")
    date_hierarchy = "submitted_at"
    list_per_page = 50

    def has_add_permission(self, request):
        return False


@admin.register(WritingExamAttempt)
class WritingExamAttemptAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "status",
        "task1_prompt",
        "task2_prompt",
        "started_at",
        "submitted_at",
        "auto_submitted",
    )
    list_filter = ("auto_submitted", "submitted_at")
    search_fields = (
        "user__username",
        "user__email",
        "task1_prompt__title",
        "task2_prompt__title",
    )
    readonly_fields = (
        "user",
        "task1_prompt",
        "task2_prompt",
        "task1_response",
        "task2_response",
        "started_at",
        "submitted_at",
        "auto_submitted",
        "updated_at",
    )
    list_select_related = ("user", "task1_prompt", "task2_prompt")
    date_hierarchy = "started_at"
    list_per_page = 50

    @admin.display(description="Status", ordering="submitted_at")
    def status(self, obj):
        return "Submitted" if obj.submitted_at else "In progress"

    def has_add_permission(self, request):
        return False
