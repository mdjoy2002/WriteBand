from collections import Counter, defaultdict
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Max, Q
from django.http import HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from chatbot.views import session_history
from evaluation.models import WritingEvaluation
from learning.forms import DailyStudyGoalForm
from learning.models import (
    DailyChallengeCompletion,
    DailyStudyGoal,
    FavoriteQuestion,
    GrammarAttempt,
    StudyActivity,
    VocabularyEntry,
)
from learning.services import badge_status, get_daily_prompt, get_streak_summary
from practice.models import WritingExamAttempt, WritingPracticeSubmission
from reading.models import ReadingAttempt, ReadingStudentAnswer


def _progress_chart(evaluations):
    history = list(evaluations.order_by("-created_at")[:10])
    history.reverse()
    if not history:
        return {
            "points": [],
            "polyline": "",
            "grid": [],
            "start": None,
            "end": None,
        }

    width = 720
    left = 48
    right = 18
    top = 18
    plot_height = 170
    plot_width = width - left - right
    points = []
    for index, evaluation in enumerate(history):
        x = (
            left + plot_width / 2
            if len(history) == 1
            else left + index * plot_width / (len(history) - 1)
        )
        band = float(evaluation.overall_band)
        y = top + (9 - band) * plot_height / 9
        points.append(
            {
                "x": round(x, 1),
                "y": round(y, 1),
                "band": evaluation.overall_band,
                "date": evaluation.created_at,
            }
        )

    return {
        "points": points,
        "polyline": " ".join(f"{point['x']},{point['y']}" for point in points),
        "grid": [
            {
                "band": band,
                "y": round(top + (9 - band) * plot_height / 9, 1),
                "label_y": round(top + (9 - band) * plot_height / 9 + 4, 1),
            }
            for band in (9, 6, 3, 0)
        ],
        "start": history[0].created_at,
        "end": history[-1].created_at,
    }


def _report_insights(reports):
    criterion_scores = defaultdict(list)
    weakness_counts = Counter()
    recommendations = []
    recommendation_set = set()

    criterion_names = {
        "task_achievement_response": "Task Achievement / Task Response",
        "coherence_cohesion": "Coherence & Cohesion",
        "lexical_resource": "Lexical Resource",
        "grammatical_range_accuracy": "Grammatical Range & Accuracy",
    }

    for report in reports:
        if not isinstance(report, dict):
            continue
        criteria = report.get("criteria", [])
        if isinstance(criteria, list):
            for criterion in criteria:
                if not isinstance(criterion, dict):
                    continue
                key = criterion.get("key")
                band = criterion.get("band")
                if (
                    isinstance(key, str)
                    and key in criterion_names
                    and not isinstance(band, bool)
                    and isinstance(band, (int, float))
                ):
                    criterion_scores[key].append(float(band))

        weaknesses = report.get("weaknesses", [])
        if isinstance(weaknesses, list):
            weakness_counts.update(
                weakness.strip()
                for weakness in weaknesses
                if isinstance(weakness, str) and weakness.strip()
            )

        suggestions = report.get("improvement_suggestions", [])
        if isinstance(suggestions, list):
            for suggestion in suggestions:
                if (
                    len(recommendations) < 4
                    and isinstance(suggestion, str)
                    and suggestion.strip()
                    and suggestion not in recommendation_set
                ):
                    recommendation_set.add(suggestion)
                    recommendations.append(suggestion)

    criterion_summary = sorted(
        (
            {
                "name": criterion_names[key],
                "average": sum(scores) / len(scores),
                "count": len(scores),
            }
            for key, scores in criterion_scores.items()
            if scores
        ),
        key=lambda item: item["average"],
    )
    return {
        "weakest_criteria": criterion_summary[:2],
        "common_weaknesses": [
            {"text": text, "count": count}
            for text, count in weakness_counts.most_common(3)
        ],
        "recommendations": recommendations,
    }


@login_required
def index(request):
    period = request.GET.get("range", "all")
    period_days = {"7d": 7, "30d": 30, "all": None}
    if period not in period_days:
        return HttpResponseBadRequest("Choose a valid analytics time range.")

    today = timezone.localdate()
    goal, _ = DailyStudyGoal.objects.get_or_create(
        user=request.user,
        goal_date=today,
    )
    if request.method == "POST":
        goal_form = DailyStudyGoalForm(request.POST)
        if goal_form.is_valid():
            goal.target_activities = goal_form.cleaned_data["target_activities"]
            goal.save(update_fields=("target_activities",))
            return redirect(f"{reverse('dashboard:index')}?range={period}")
    else:
        goal_form = DailyStudyGoalForm(
            initial={"target_activities": goal.target_activities}
        )

    all_evaluations = WritingEvaluation.objects.filter(user=request.user)
    days = period_days[period]
    previous_summary = None
    if days:
        cutoff = timezone.now() - timedelta(days=days)
        evaluations = all_evaluations.filter(created_at__gte=cutoff)
        previous_summary = all_evaluations.filter(
            created_at__gte=cutoff - timedelta(days=days),
            created_at__lt=cutoff,
        ).aggregate(average=Avg("overall_band"))
    else:
        evaluations = all_evaluations
    evaluations = evaluations.select_related("prompt")
    summary = evaluations.aggregate(
        total=Count("pk"),
        average=Avg("overall_band"),
        highest=Max("overall_band"),
    )
    task1_summary = evaluations.exclude(
        prompt__category__startswith="task_2_"
    ).aggregate(count=Count("pk"), average=Avg("overall_band"))
    task2_summary = evaluations.filter(
        prompt__category__startswith="task_2_"
    ).aggregate(count=Count("pk"), average=Avg("overall_band"))

    reports = list(evaluations.values_list("report", flat=True))
    insights = _report_insights(reports)
    recommendations = []
    if insights["weakest_criteria"]:
        weakest = insights["weakest_criteria"][0]
        recommendations.append(
            f"Focus on {weakest['name']}; its average estimated band is "
            f"{weakest['average']:.1f} across {weakest['count']} reports."
        )
    if task1_summary["average"] is not None and task2_summary["average"] is not None:
        if task1_summary["average"] < task2_summary["average"]:
            recommendations.append(
                "Prioritize Task 1 practice based on your task-level average bands."
            )
        elif task2_summary["average"] < task1_summary["average"]:
            recommendations.append(
                "Prioritize Task 2 practice based on your task-level average bands."
            )
    recommendations.extend(insights["recommendations"])
    period_delta = None
    if previous_summary and summary["average"] is not None:
        previous_average = previous_summary["average"]
        if previous_average is not None:
            period_delta = summary["average"] - previous_average

    daily_prompt = get_daily_prompt(today)
    activity_count = StudyActivity.objects.filter(
        user=request.user,
        activity_date=today,
    ).count()
    achievements = badge_status(request.user)
    grammar_summary = GrammarAttempt.objects.filter(user=request.user).aggregate(
        total=Count("pk"),
        correct=Count("pk", filter=Q(is_correct=True)),
    )
    reading_attempts = ReadingAttempt.objects.filter(user=request.user)
    completed_reading_attempts = reading_attempts.filter(submitted_at__isnull=False)
    reading_summary = completed_reading_attempts.aggregate(
        count=Count("pk"),
        average=Avg("estimated_band"),
        highest=Max("estimated_band"),
    )

    return render(
        request,
        "dashboard/index.html",
        {
            "period": period,
            "total_tests": summary["total"],
            "average_band": summary["average"],
            "highest_band": summary["highest"],
            "task1_average": task1_summary["average"],
            "task1_count": task1_summary["count"],
            "task2_average": task2_summary["average"],
            "task2_count": task2_summary["count"],
            "recent_evaluations": evaluations[:8],
            "progress_chart": _progress_chart(evaluations),
            **insights,
            "recommendations": recommendations,
            "has_evaluations": summary["total"] > 0,
            "period_delta": period_delta,
            "daily_goal": goal,
            "goal_form": goal_form,
            "activity_count": activity_count,
            "goal_progress": min(
                100,
                round(activity_count * 100 / goal.target_activities),
            ),
            "streak": get_streak_summary(request.user, today=today),
            "daily_prompt": daily_prompt,
            "challenge_complete": (
                daily_prompt is not None
                and DailyChallengeCompletion.objects.filter(
                    user=request.user,
                    challenge_date=today,
                ).exists()
            ),
            "favorite_count": FavoriteQuestion.objects.filter(
                user=request.user
            ).count(),
            "vocabulary_count": VocabularyEntry.objects.filter(
                user=request.user
            ).count(),
            "grammar_total": grammar_summary["total"],
            "grammar_correct": grammar_summary["correct"],
            "achievements": achievements,
            "earned_achievements": [
                achievement for achievement in achievements if achievement["earned"]
            ][:4],
            "badge_total": len(achievements),
            "reading_summary": reading_summary,
            "reading_recent_attempts": completed_reading_attempts.select_related(
                "test"
            )[:5],
            "reading_active_attempts": reading_attempts.filter(
                submitted_at__isnull=True
            ).select_related("test")[:3],
        },
    )


@login_required
def history(request):
    practice_submissions = list(
        WritingPracticeSubmission.objects.filter(user=request.user).select_related(
            "prompt"
        )
    )
    for submission in practice_submissions:
        submission.word_count = len(submission.response_text.split())

    return render(
        request,
        "dashboard/history.html",
        {
            "practice_submissions": practice_submissions,
            "exam_attempts": WritingExamAttempt.objects.filter(
                user=request.user
            ).select_related("task1_prompt", "task2_prompt"),
            "evaluations": WritingEvaluation.objects.filter(
                user=request.user
            ).select_related("prompt"),
            "reading_attempts": ReadingAttempt.objects.filter(
                user=request.user
            ).select_related("test"),
            "chat_turns": session_history(request.session),
        },
    )
