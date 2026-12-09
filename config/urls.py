from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from siteconfig.views import home_page


urlpatterns = [
    path("", include("siteconfig.urls")),
    path("", home_page, name="home"),
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("practice/", include("practice.urls")),
    path("evaluation/", include("evaluation.urls")),
    path("chatbot/", include("chatbot.urls")),
    path("dashboard/", include("dashboard.urls")),
    path("learning/", include("learning.urls")),
    path("reading/", include("reading.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
