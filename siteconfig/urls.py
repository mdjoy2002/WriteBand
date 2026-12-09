from django.urls import path

from . import views

app_name = "siteconfig"

urlpatterns = [
    path("team/<slug:member_slug>/", views.team_member, name="team_member"),
    path(
        "courses/enroll/<slug:course_slug>/",
        views.course_enrollment,
        name="course_enroll",
    ),
]
