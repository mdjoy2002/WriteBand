from django.contrib import admin

from .models import SiteSettings


admin.site.site_header = "WriteBand administration"
admin.site.site_title = "WriteBand admin"
admin.site.index_title = "Manage users, writing prompts, reports, and site content"


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        (
            "Branding",
            {"fields": ("site_name", "footer_tagline", "support_email")},
        ),
        (
            "Homepage content",
            {
                "fields": (
                    "homepage_eyebrow",
                    "homepage_heading",
                    "homepage_highlight",
                    "homepage_tagline",
                )
            },
        ),
        ("Announcement", {"fields": ("announcement",)}),
        ("Record", {"fields": ("updated_at",)}),
    )
    readonly_fields = ("updated_at",)
    list_display = ("site_name", "support_email", "updated_at")

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        obj.pk = 1
        super().save_model(request, obj, form, change)
