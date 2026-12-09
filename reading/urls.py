from django.urls import path

from . import ai_views, views


app_name = "reading"
urlpatterns = [
    path("", views.index, name="index"),
    path("history/", views.history, name="history"),
    path("tests/<slug:slug>/", views.test_detail, name="test_detail"),
    path("tests/<slug:slug>/start/", views.start_attempt, name="start_attempt"),
    path("attempts/<int:pk>/", views.attempt, name="attempt"),
    path("attempts/<int:pk>/save/", views.save_answer, name="save_answer"),
    path("attempts/<int:pk>/submit/", views.submit, name="submit"),
    path("attempts/<int:pk>/result/", views.result, name="result"),
    path(
        "attempts/<int:pk>/ai/passage-explanation/",
        ai_views.passage_explanation,
        name="ai_passage_explanation",
    ),
    path(
        "attempts/<int:pk>/ai/vocabulary/",
        ai_views.vocabulary_lookup,
        name="ai_vocabulary_lookup",
    ),
    path(
        "attempts/<int:pk>/ai/questions/<int:question_id>/explanation/",
        ai_views.answer_explanation,
        name="ai_answer_explanation",
    ),
    path(
        "attempts/<int:pk>/ai/questions/<int:question_id>/paraphrase/",
        ai_views.paraphrase_analysis,
        name="ai_paraphrase",
    ),
    path("attempts/<int:pk>/ai/tutor/", ai_views.tutor_message, name="ai_tutor"),
    path("ai/weakness/", ai_views.analyze_weakness, name="ai_weakness"),
    path("vocabulary/", ai_views.vocabulary_list, name="vocabulary"),
    path(
        "vocabulary/<int:pk>/remove/",
        ai_views.vocabulary_remove,
        name="vocabulary_remove",
    ),
    path("vocabulary/quiz/", ai_views.vocabulary_quiz, name="vocabulary_quiz"),
    path("admin-preview/<int:pk>/", views.admin_preview, name="admin_preview"),
]
