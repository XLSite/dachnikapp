from django.contrib import admin
from django.urls import path
from ninja import NinjaAPI

api = NinjaAPI(title="Dachnik API", version="0.1")


@api.get("/health")
def health(request):
    return {"status": "ok"}


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", api.urls),
]