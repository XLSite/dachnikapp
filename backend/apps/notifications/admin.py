from django.contrib import admin, messages
from unfold.admin import ModelAdmin

from .channels import notify
from .models import NotificationSettings, SentNotification


@admin.register(NotificationSettings)
class NotificationSettingsAdmin(ModelAdmin):
    list_display = ("__str__", "email_enabled", "email", "shortage_horizon_days")
    fields = ("email_enabled", "email", "shortage_horizon_days")
    actions = ["send_test"]

    def has_add_permission(self, request):
        return not NotificationSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        NotificationSettings.get()          # запись создаётся автоматически
        return super().changelist_view(request, extra_context)

    @admin.action(description="Отправить тестовое письмо")
    def send_test(self, request, queryset):
        if notify("Дачник: тест", "🌱 Тестовое письмо от «Дачника»: уведомления работают."):
            self.message_user(request, "Письмо отправлено", messages.SUCCESS)
        else:
            self.message_user(request, "Не отправлено: проверьте адрес, галочку и настройки SMTP",
                              messages.ERROR)


@admin.register(SentNotification)
class SentNotificationAdmin(ModelAdmin):
    list_display = ("kind", "object_id", "date", "created_at")
    list_filter = ("kind",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False