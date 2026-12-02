from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class WritingEvaluation(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="writing_evaluations",
    )
    prompt = models.ForeignKey(
        "practice.WritingPrompt",
        on_delete=models.PROTECT,
        related_name="evaluations",
    )
    overall_band = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        validators=[MinValueValidator(0), MaxValueValidator(9)],
    )
    report = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [
            models.Index(
                fields=("user", "-created_at"),
                name="evaluation_user_date_idx",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.prompt} ({self.overall_band})"