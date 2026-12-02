from django.contrib import admin

from .models import (
    DailyChallengeCompletion,
    DailyStudyGoal,
    FavoriteQuestion,
    GrammarAttempt,
    GrammarQuestion,
    GrammarRule,
    GrammarTopic,
    StudyActivity,
    UserAchievement,
    VocabularyEntry,
)


@admin.register(GrammarTopic)
class GrammarTopicAdmin(admin.ModelAdmin):
    list_display = ("name", "sort_order", "is_active")
    list_editable = ("sort_order", "is_active")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(GrammarRule)
class GrammarRuleAdmin(admin.ModelAdmin):
    list_display = ("title", "topic", "is_active")
    list_filter = ("topic", "is_active")
    search_fields = ("title", "explanation", "example", "common_mistake")


@admin.register(GrammarQuestion)
class GrammarQuestionAdmin(admin.ModelAdmin):
    list_display = (
        "question_text",
        "category",
        "topic",
        "difficulty",
        "is_active",
        "updated_at",
    )
    list_filter = ("category", "topic", "difficulty", "is_active")
    search_fields = ("question_text", "explanation", "topic__name")
    list_editable = ("is_active",)


@admin.register(GrammarAttempt)
class GrammarAttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "question", "is_correct", "created_at")
    list_filter = ("is_correct", "created_at")
    search_fields = ("user__username", "user__email", "question__question_text")
    readonly_fields = ("user", "question", "selected_answer", "is_correct", "created_at")
    list_select_related = ("user", "question")
    date_hierarchy = "created_at"
    list_per_page = 50

    def has_add_permission(self, request):
        return False


@admin.register(FavoriteQuestion)
class FavoriteQuestionAdmin(admin.ModelAdmin):
    list_display = ("user", "prompt", "created_at")
    search_fields = ("user__username", "user__email", "prompt__title")
    readonly_fields = ("user", "prompt", "created_at")
    list_select_related = ("user", "prompt")

    def has_add_permission(self, request):
        return False


@admin.register(VocabularyEntry)
class VocabularyEntryAdmin(admin.ModelAdmin):
    list_display = ("user", "word", "is_learned", "source_prompt", "updated_at")
    list_filter = ("is_learned", "updated_at")
    search_fields = ("user__username", "user__email", "word", "meaning")
    readonly_fields = (
        "user",
        "source_prompt",
        "word",
        "meaning",
        "example",
        "is_learned",
        "created_at",
        "updated_at",
    )
    list_select_related = ("user", "source_prompt")
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False


@admin.register(DailyChallengeCompletion)
class DailyChallengeCompletionAdmin(admin.ModelAdmin):
    list_display = ("user", "prompt", "challenge_date", "completed_at")
    list_filter = ("challenge_date",)
    search_fields = ("user__username", "user__email", "prompt__title")
    readonly_fields = ("user", "prompt", "challenge_date", "completed_at")
    list_select_related = ("user", "prompt")
    date_hierarchy = "challenge_date"

    def has_add_permission(self, request):
        return False


@admin.register(StudyActivity)
class StudyActivityAdmin(admin.ModelAdmin):
    list_display = ("user", "activity_type", "activity_date", "created_at")
    list_filter = ("activity_type", "activity_date")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("user", "activity_type", "activity_date", "created_at")
    list_select_related = ("user",)
    date_hierarchy = "activity_date"

    def has_add_permission(self, request):
        return False


@admin.register(DailyStudyGoal)
class DailyStudyGoalAdmin(admin.ModelAdmin):
    list_display = ("user", "goal_date", "target_activities")
    list_filter = ("goal_date",)
    search_fields = ("user__username", "user__email")
    readonly_fields = ("user", "goal_date", "target_activities")
    list_select_related = ("user",)


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ("user", "badge_code", "earned_at")
    list_filter = ("badge_code", "earned_at")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("user", "badge_code", "earned_at")
    list_select_related = ("user",)
    date_hierarchy = "earned_at"

    def has_add_permission(self, request):
        return False
