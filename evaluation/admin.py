from django.contrib import admin

from .models import WritingEvaluation


@admin.register(WritingEvaluation)
class WritingEvaluationAdmin(admin.ModelAdmin):
    list_display = ("user", "prompt", "overall_band", "created_at")
    list_filter = ("prompt__category", "created_at")
    search_fields = ("user__username", "user__email", "prompt__title")
    readonly_fields = ("user", "prompt", "overall_band", "report", "created_at")
    list_select_related = ("user", "prompt")
    date_hierarchy = "created_at"
    list_per_page = 50

    def has_add_permission(self, request):
        return False
