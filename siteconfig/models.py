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
        default="A smarter way to build your IELTS confidence",
    )
    homepage_heading = models.CharField(
        max_length=100,
        default="Your next IELTS milestone",
    )
    homepage_highlight = models.CharField(
        max_length=100,
        default="starts with one focused session.",
    )
    homepage_tagline = models.TextField(
        default=(
            "Practice IELTS Writing and Reading, learn from feedback, and turn steady "
            "effort into confident progress."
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


class CourseEnrollment(models.Model):
    course_slug = models.SlugField(max_length=50)
    course_title = models.CharField(max_length=120)
    price_bdt = models.PositiveSmallIntegerField()
    email = models.EmailField()
    email_sent = models.BooleanField(default=False)
    email_sent_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("course_slug", "email"),
                name="unique_course_enrollment_email",
            )
        ]

    def __str__(self):
        return f"{self.course_title} - {self.email}"
