from ninja.security import django_auth
from ninja_extra import NinjaExtraAPI
from ninja_jwt.authentication import JWTAuth
from ninja_jwt.controller import NinjaJWTDefaultController

# Принимаются оба способа: сессия (админка, страница календаря) и JWT (Quasar, мобильное приложение)
api = NinjaExtraAPI(title="Dachnik API", version="0.4", auth=[JWTAuth(), django_auth])
api.register_controllers(NinjaJWTDefaultController)   # /api/token/pair, /refresh, /verify


@api.get("/health", auth=None, tags=["Служебное"])
def health(request):
    return {"status": "ok"}


api.add_router("/tasks", "apps.tasks.api.router")
api.add_router("/inventory", "apps.inventory.api.router")
api.add_router("/knowledge", "apps.knowledge.api.router")
api.add_router("/garden", "apps.garden.api.router")