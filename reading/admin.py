import json

from django.contrib import admin
from django import forms
from django.conf import settings
from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import path, reverse
from django.utils.html import format_html

from config.ai_providers import configured_providers

from .ai_services import (
    ReadingAIError,
    generate_question_drafts,
    validate_question_drafts,
)
from .models import (
    ReadingAnswerOption,
    ReadingAIFeature,
    ReadingAIInteraction,
    ReadingAttempt,
    ReadingBandConversion,
    ReadingPassage,
    ReadingQuestion,
    ReadingQuestionType,
    SavedVocabulary,
    ReadingStudentAnswer,
    ReadingTest,
)


class QuestionGenerationForm(forms.Form):
    question_types = forms.MultipleChoiceField(
        choices=ReadingQuestionType.choices,
        widget=forms.SelectMultiple(attrs={"size": 10}),
        help_text="Select the question formats the AI may generate.",
    )
    count = forms.IntegerField(min_value=1, max_value=10, initial=5)


class ReadingPassageInline(admin.TabularInline):
    model = ReadingPassage
    extra = 0
    fields = ("section_number", "title", "instructions")
    show_change_link = True


class ReadingQuestionInline(admin.TabularInline):
    model = ReadingQuestion
    extra = 0
    exclude = ("test",)
    fields = (
        "question_number",
        "question_type",
        "question_text",
        "correct_answers",
        "allow_multiple_answers",
        "word_limit",
        "sort_order",
    )
    show_change_link = True


class ReadingAnswerOptionInline(admin.TabularInline):
    model = ReadingAnswerOption
    extra = 0
    fields = ("label", "text", "sort_order")


@admin.register(ReadingTest)
class ReadingTestAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "test_type",
        "test_format",
        "duration_minutes",
        "is_published",
        "preview_link",
    )
    list_filter = ("test_type", "test_format", "is_published")
    search_fields = ("title", "slug", "description")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "updated_at", "preview_link")
    inlines = (ReadingPassageInline,)
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "title",
                    "slug",
                    "test_type",
                    "test_format",
                    "description",
                    "duration_minutes",
                    "is_published",
                    "preview_link",
                )
            },
        ),
        ("Timestamps", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )

    @admin.display(description="Preview")
    def preview_link(self, obj):
        if not obj or not obj.pk:
            return "Save the test to preview it."
        url = reverse("reading:admin_preview", args=(obj.pk,))
        return format_html('<a href="{}" target="_blank" rel="noopener">Preview test</a>', url)


@admin.register(ReadingPassage)
class ReadingPassageAdmin(admin.ModelAdmin):
    list_display = ("title", "test", "section_number", "question_count")
    list_filter = ("test__test_type", "test")
    search_fields = ("title", "test__title", "body")
    list_select_related = ("test",)
    inlines = (ReadingQuestionInline,)
    fields = (
        "test",
        "section_number",
        "title",
        "instructions",
        "body",
        "generate_questions_link",
    )
    readonly_fields = ("generate_questions_link",)
    list_per_page = 40

    def get_urls(self):
        custom_urls = [
            path(
                "<path:object_id>/generate-questions/",
                self.admin_site.admin_view(self.generate_questions),
                name="reading_readingpassage_generate_questions",
            )
        ]
        return custom_urls + super().get_urls()

    @admin.display(description="AI question drafts")
    def generate_questions_link(self, obj):
        if not obj or not obj.pk:
            return "Save this passage before generating question drafts."
        url = reverse(
            "admin:reading_readingpassage_generate_questions",
            args=(obj.pk,),
        )
        return format_html(
            '<a class="button" href="{}">Generate and review questions</a>',
            url,
        )

    def generate_questions(self, request, object_id):
        passage = get_object_or_404(
            ReadingPassage.objects.select_related("test"),
            pk=object_id,
        )
        if not self.has_change_permission(request, passage):
            raise PermissionDenied
        if not request.user.has_perm("reading.add_readingquestion"):
            raise PermissionDenied

        form = QuestionGenerationForm(
            request.POST if request.method == "POST" else None
        )
        drafts_json = request.POST.get("drafts_json", "")
        error = ""
        provider = ""
        cached = False
        action = request.POST.get("action", "") if request.method == "POST" else ""

        if request.method == "POST" and action == "generate" and form.is_valid():
            try:
                drafts, provider, cached = generate_question_drafts(
                    request.user,
                    passage,
                    form.cleaned_data["question_types"],
                    form.cleaned_data["count"],
                )
            except ReadingAIError as exc:
                error = str(exc)
            else:
                drafts_json = json.dumps(drafts, ensure_ascii=False, indent=2)
                if cached:
                    messages.info(request, "Loaded a cached draft. Review it before saving.")

        elif request.method == "POST" and action == "save":
            raw_types = request.POST.getlist("question_types")
            try:
                requested_count = int(request.POST.get("count", ""))
                decoded_drafts = json.loads(drafts_json)
                requested_types = raw_types or [
                    question_type
                    for question_type, _label in ReadingQuestionType.choices
                ]
                drafts = validate_question_drafts(
                    decoded_drafts,
                    requested_types,
                    requested_count,
                )
                if requested_count > 10:
                    raise ReadingAIError("Review at most 10 questions at a time.")
                next_number = (
                    passage.test.questions.order_by("-question_number")
                    .values_list("question_number", flat=True)
                    .first()
                    or 0
                ) + 1
                if next_number + len(drafts["questions"]) - 1 > 40:
                    raise ReadingAIError("The test cannot contain more than 40 numbered questions.")
            except (ValueError, json.JSONDecodeError, ReadingAIError) as exc:
                error = str(exc) or "Enter a valid question count and draft."
            else:
                try:
                    with transaction.atomic():
                        if passage.test.is_published:
                            passage.test.is_published = False
                            passage.test.save(update_fields=("is_published", "updated_at"))
                        for offset, draft in enumerate(drafts["questions"]):
                            question = ReadingQuestion(
                                test=passage.test,
                                passage=passage,
                                question_number=next_number + offset,
                                question_type=draft["question_type"],
                                question_text=draft["question_text"],
                                correct_answers=draft["correct_answers"],
                                explanation=draft["explanation"],
                                word_limit=draft["word_limit"],
                                allow_multiple_answers=draft["allow_multiple_answers"],
                            )
                            question.full_clean()
                            question.save()
                            for option in draft["options"]:
                                answer_option = ReadingAnswerOption(
                                    question=question,
                                    label=option["label"],
                                    text=option["text"],
                                )
                                answer_option.full_clean()
                                answer_option.save()
                except ValidationError as exc:
                    error = f"Generated questions failed validation: {exc}"
                else:
                    messages.success(
                        request,
                        "Reviewed questions saved as unpublished test content. Verify the answer keys before publishing.",
                    )
                    return redirect(
                        reverse("admin:reading_readingpassage_change", args=(passage.pk,))
                    )

        elif request.method == "POST":
            error = "Choose whether to generate drafts or save the reviewed questions."

        return render(
            request,
            "admin/reading/question_generation.html",
            {
                **self.admin_site.each_context(request),
                "opts": self.model._meta,
                "title": f"Generate questions for {passage.title}",
                "passage": passage,
                "form": form,
                "drafts_json": drafts_json,
                "error": error,
                "provider": provider,
                "cached": cached,
                "ai_enabled": (
                    settings.READING_AI_ENABLED and bool(configured_providers())
                ),
                "opts_question_types": ReadingQuestionType.choices,
            },
        )

    def save_formset(self, request, form, formset, change):
        if formset.model is not ReadingQuestion:
            return super().save_formset(request, form, formset, change)
        instances = formset.save(commit=False)
        for deleted_object in formset.deleted_objects:
            deleted_object.delete()
        for instance in instances:
            instance.test = form.instance.test
            instance.save()
        formset.save_m2m()

    @admin.display(description="Questions")
    def question_count(self, obj):
        return obj.questions.count()


@admin.register(ReadingQuestion)
class ReadingQuestionAdmin(admin.ModelAdmin):
    list_display = (
        "question_number",
        "question_type",
        "test",
        "passage",
        "option_count",
    )
    list_filter = ("question_type", "test__test_type", "test")
    search_fields = ("question_text", "test__title", "passage__title")
    list_select_related = ("test", "passage")
    inlines = (ReadingAnswerOptionInline,)
    fields = (
        "test",
        "passage",
        "question_number",
        "question_type",
        "question_text",
        "correct_answers",
        "explanation",
        "word_limit",
        "allow_multiple_answers",
        "sort_order",
    )

    @admin.display(description="Options")
    def option_count(self, obj):
        return obj.options.count()


@admin.register(ReadingBandConversion)
class ReadingBandConversionAdmin(admin.ModelAdmin):
    list_display = ("test_type", "raw_score_min", "raw_score_max", "band_score", "note")
    list_filter = ("test_type",)
    list_editable = ("raw_score_max", "band_score", "note")
    ordering = ("test_type", "raw_score_min")


class ReadingStudentAnswerInline(admin.TabularInline):
    model = ReadingStudentAnswer
    extra = 0
    can_delete = False
    readonly_fields = ("question", "answer", "is_correct", "saved_at")
    fields = readonly_fields

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(ReadingAttempt)
class ReadingAttemptAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "test",
        "scope",
        "correct_count",
        "estimated_band",
        "started_at",
        "submitted_at",
    )
    list_filter = ("test__test_type", "scope", "auto_submitted", "submitted_at")
    search_fields = ("user__username", "user__email", "test__title")
    list_select_related = ("user", "test")
    readonly_fields = tuple(
        field.name
        for field in ReadingAttempt._meta.fields
        if field.name not in {"id"}
    )
    inlines = (ReadingStudentAnswerInline,)
    date_hierarchy = "started_at"

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ReadingStudentAnswer)
class ReadingStudentAnswerAdmin(admin.ModelAdmin):
    list_display = ("attempt", "question", "is_correct", "saved_at")
    list_filter = ("is_correct", "attempt__test__test_type")
    search_fields = ("attempt__user__username", "question__question_text")
    readonly_fields = ("attempt", "question", "answer", "is_correct", "saved_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ReadingAIInteraction)
class ReadingAIInteractionAdmin(admin.ModelAdmin):
    list_display = ("user", "feature", "provider", "created_at")
    list_filter = ("feature", "provider")
    search_fields = ("user__username", "user__email")
    list_select_related = ("user", "attempt")
    readonly_fields = tuple(field.name for field in ReadingAIInteraction._meta.fields)
    fields = readonly_fields

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return request.user.has_perm("reading.view_readingaiinteraction")


@admin.register(SavedVocabulary)
class SavedVocabularyAdmin(admin.ModelAdmin):
    list_display = ("user", "word", "part_of_speech", "created_at")
    list_filter = ("part_of_speech",)
    search_fields = ("word", "meaning_bn", "definition", "user__username")
    list_select_related = ("user",)
    readonly_fields = tuple(field.name for field in SavedVocabulary._meta.fields)
    fields = readonly_fields

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return request.user.has_perm("reading.view_savedvocabulary")
