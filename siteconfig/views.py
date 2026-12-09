from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from accounts.backends import EmailDeliveryError

from .courses import COURSE_CATALOG, COURSES_BY_SLUG
from .forms import CourseEnrollmentForm
from .models import CourseEnrollment
from .services import send_course_enrollment_confirmation


TEAM_MEMBERS = {
    "farhaz-ahmed": {
        "name": "Farhaz Ahmed",
        "student_id": "20222059010",
        "photo": "images/team/farhaz.jpg",
        "position": "01",
        "role": "IELTS feature ideation",
        "contribution_title": "IELTS feature ideas",
        "contributions": (
            "Contributed ideas for IELTS practice and learning functionality.",
            "Helped shape the direction of WriteBand's IELTS feature set.",
        ),
    },
    "imtiaz-sarder": {
        "name": "Md. Imtiaz Sarder",
        "student_id": "20232150010",
        "photo": "images/team/imtiaz.jpeg",
        "position": "02",
        "role": "Developer · IELTS feature implementation",
        "contribution_title": "Coding and implementation",
        "contributions": (
            "Developed and coded WriteBand's core IELTS functionality.",
            "Implemented the team's ideas as working platform features.",
        ),
    },
    "shamman-hossan": {
        "name": "Shamman Hossan",
        "student_id": "20232157010",
        "photo": "images/team/shamman.jpg",
        "position": "03",
        "role": "Design ideas · review and improvement",
        "contribution_title": "Design, review and refinement",
        "contributions": (
            "Contributed design ideas for the IELTS practice experience.",
            "Reviewed the interface to identify issues and areas for improvement.",
            "Suggested corrections to make the experience clearer and more polished.",
        ),
    },
}


def home_page(request):
    return render(request, "home.html", {"courses": COURSE_CATALOG})


def team_member(request, member_slug):
    member = TEAM_MEMBERS.get(member_slug)
    if member is None:
        raise Http404("Team member not found.")

    return render(
        request,
        "siteconfig/team_member.html",
        {"member": member},
    )


@require_http_methods(["GET", "POST"])
def course_enrollment(request, course_slug):
    course = COURSES_BY_SLUG.get(course_slug)
    if course is None:
        raise Http404("Course not found.")

    initial = {}
    if request.user.is_authenticated and request.user.email:
        initial["email"] = request.user.email

    form = CourseEnrollmentForm(
        data=request.POST if request.method == "POST" else None,
        initial=initial if request.method == "GET" else None,
    )
    if request.method == "POST" and form.is_valid():
        enrollment, _ = CourseEnrollment.objects.get_or_create(
            course_slug=course["slug"],
            email=form.cleaned_data["email"],
            defaults={
                "course_title": course["title"],
                "price_bdt": course["price_bdt"],
            },
        )

        if enrollment.email_sent:
            messages.info(
                request,
                "A demo enrollment request is already on file for this course. "
                "Please check your inbox for its confirmation.",
            )
        else:
            try:
                delivered = send_course_enrollment_confirmation(enrollment, request)
            except EmailDeliveryError:
                messages.error(
                    request,
                    "Your demo enrollment request was saved, but we could not send "
                    "the confirmation email. Please try again later.",
                )
            else:
                if delivered:
                    enrollment.email_sent = True
                    enrollment.email_sent_at = timezone.now()
                    enrollment.save(update_fields=("email_sent", "email_sent_at"))
                    messages.success(
                        request,
                        f"Demo enrollment received for {course['title']}. "
                        f"Confirmation email sent to {enrollment.email}.",
                    )
                else:
                    messages.warning(
                        request,
                        "Your demo enrollment request was saved. This local setup "
                        "prints emails to the server console instead of delivering "
                        "them; configure SMTP or Brevo to send it to the address.",
                    )

        return redirect(f"{reverse('home')}#courses")

    return render(
        request,
        "siteconfig/course_enrollment.html",
        {"course": course, "form": form},
    )
