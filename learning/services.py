from datetime import timedelta

from django.utils import timezone

from practice.models import WritingPrompt

from .models import BADGE_CHOICES, StudyActivity, UserAchievement


BADGE_DETAILS = {
    "first_evaluation": {
        "title": "First Feedback",
        "description": "Complete your first AI writing evaluation.",
    },
    "five_evaluations": {
        "title": "Steady Writer",
        "description": "Complete five AI writing evaluations.",
    },
    "first_challenge": {
        "title": "Challenge Accepted",
        "description": "Finish a daily writing challenge.",
    },
    "seven_day_streak": {
        "title": "Seven-Day Streak",
        "description": "Study on seven consecutive days.",
    },
    "ten_vocabulary": {
        "title": "Word Collector",
        "description": "Save ten vocabulary entries.",
    },
    "ten_grammar": {
        "title": "Grammar Builder",
        "description": "Attempt ten grammar exercises.",
    },
    "ten_favorites": {
        "title": "Prompt Curator",
        "description": "Save ten favorite writing prompts.",
    },
    "seven_study_days": {
        "title": "Consistent Learner",
        "description": "Study on seven different days.",
    },
}


def get_daily_prompt(day=None):
    day = day or timezone.localdate()
    prompts = list(WritingPrompt.objects.filter(is_active=True).order_by("pk"))
    if not prompts:
        return None
    return prompts[day.toordinal() % len(prompts)]


def get_streak_summary(user, today=None):
    today = today or timezone.localdate()
    dates = set(
        StudyActivity.objects.filter(user=user).values_list("activity_date", flat=True)
    )

    current = 0
    cursor = today if today in dates else today - timedelta(days=1)
    while cursor in dates:
        current += 1
        cursor -= timedelta(days=1)

    best = 0
    run = 0
    previous = None
    for activity_date in sorted(dates):
        run = run + 1 if previous and activity_date == previous + timedelta(days=1) else 1
        best = max(best, run)
        previous = activity_date

    return {"current": current, "best": best, "active_dates": len(dates)}


def badge_status(user):
    earned = set(
        UserAchievement.objects.filter(user=user).values_list("badge_code", flat=True)
    )
    return [
        {
            "code": code,
            "title": BADGE_DETAILS[code]["title"],
            "description": BADGE_DETAILS[code]["description"],
            "earned": code in earned,
        }
        for code, _ in BADGE_CHOICES
    ]


def award_achievements(user):
    from evaluation.models import WritingEvaluation

    from .models import (
        DailyChallengeCompletion,
        FavoriteQuestion,
        GrammarAttempt,
        VocabularyEntry,
    )

    today = timezone.localdate()
    streak = get_streak_summary(user, today=today)
    study_days = (
        StudyActivity.objects.filter(user=user)
        .values("activity_date")
        .distinct()
        .count()
    )
    achievements = {
        "first_evaluation": WritingEvaluation.objects.filter(user=user).exists(),
        "five_evaluations": WritingEvaluation.objects.filter(user=user).count() >= 5,
        "first_challenge": DailyChallengeCompletion.objects.filter(user=user).exists(),
        "seven_day_streak": streak["best"] >= 7,
        "ten_vocabulary": VocabularyEntry.objects.filter(user=user).count() >= 10,
        "ten_grammar": GrammarAttempt.objects.filter(user=user).count() >= 10,
        "ten_favorites": FavoriteQuestion.objects.filter(user=user).count() >= 10,
        "seven_study_days": study_days >= 7,
    }
    for badge_code, earned in achievements.items():
        if earned:
            UserAchievement.objects.get_or_create(user=user, badge_code=badge_code)


def record_study_activity(user, activity_type):
    activity = StudyActivity.objects.create(
        user=user,
        activity_type=activity_type,
    )
    award_achievements(user)
    return activity
