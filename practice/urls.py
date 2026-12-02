from django.urls import path

from . import views


app_name = "practice"
urlpatterns = [
    path("", views.index, name="index"),
    path("exam/", views.exam_index, name="exam_index"),
    path("exam/start/", views.start_exam, name="start_exam"),
    path("exam/history/", views.exam_history, name="exam_history"),
    path("exam/<int:pk>/", views.exam_session, name="exam_session"),
    path("exam/<int:pk>/autosave/", views.exam_autosave, name="exam_autosave"),
    path("exam/<int:pk>/submit/", views.exam_submit, name="exam_submit"),
    path(
        "exam/attempts/<int:pk>/",
        views.exam_attempt_detail,
        name="exam_attempt_detail",
    ),
    path("<slug:slug>/model-answer/", views.model_answer, name="model_answer"),
    path("<slug:slug>/", views.prompt_detail, name="prompt_detail"),
]
