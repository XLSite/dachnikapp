from ninja import NinjaAPI
from ninja.security import django_auth

# По умолчанию все эндпоинты требуют входа (сессия Django)
api = NinjaAPI(title="Dachnik API", version="0.2", auth=django_auth)


@api.get("/health", auth=None, tags=["Служебное"])
def health(request):
    return {"status": "ok"}


api.add_router("/tasks", "apps.tasks.api.router")
api.add_router("/inventory", "apps.inventory.api.router")
api.add_router("/knowledge", "apps.knowledge.api.router")