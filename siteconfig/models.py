from django.db import models


class SiteSettings(models.Model):
    id = models.PositiveSmallIntegerField(
        primary_key=True,
        default=1,
        editable=False,
    )
    site_name = models.CharField(max_length=80, default="WriteBand")
    homepage_eyebrow = models.CharField(
        max_length=100,
        default="Your IELTS writing practice space",
    )
    homepage_heading = models.CharField(
        max_length=100,
        default="Write with purpose.",
    )
    homepage_highlight = models.CharField(
        max_length=100,
        default="Grow with every draft.",
    )
    homepage_tagline = models.TextField(
        default=(
            "Build the skills and confidence to take on IELTS Writing. "
            "Practice both tasks, find your rhythm, and make every writing session count."
        )
    )
    announcement = models.TextField(
        blank=True,
        help_text="Optional announcement displayed on every page.",
    )
    support_email = models.EmailField(blank=True)
    footer_tagline = models.CharField(
        max_length=160,
        default="Make every writing session count.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Website settings"
        verbose_name_plural = "Website settings"

    def __str__(self):
        return self.site_name
