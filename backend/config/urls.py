from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from apps.tasks.views import calendar_page
from .api import api

urlpatterns = [
    path("admin/calendar/", calendar_page, name="calendar"),  # раньше admin/
    path("admin/", admin.site.urls),
    path("api/", api.urls),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)