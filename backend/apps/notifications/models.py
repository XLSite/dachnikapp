from django.db import models


class NotificationSettings(models.Model):
    """Единственная запись с настройками уведомлений"""
    email_enabled = models.BooleanField("Отправлять на email", default=True)
    email = models.EmailField("Email получателя", blank=True)
    shortage_horizon_days = models.PositiveSmallIntegerField(
        "Горизонт списка покупок, дней", default=14)

    class Meta:
        verbose_name = "Настройки уведомлений"
        verbose_name_plural = "Настройки уведомлений"

    def __str__(self):
        return "Настройки уведомлений"

    @classmethod
    def get(cls) -> "NotificationSettings":
        return cls.objects.get_or_create(pk=1)[0]


class SentNotification(models.Model):
    """Что уже отправлено: защита от повторных писем"""
    kind = models.CharField("Тип", max_length=30)
    object_id = models.PositiveIntegerField("Объект", default=0)
    date = models.DateField("Дата")
    created_at = models.DateTimeField("Отправлено", auto_now_add=True)

    class Meta:
        verbose_name = "Отправленное уведомление"
        verbose_name_plural = "Отправленные уведомления"
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["kind", "object_id", "date"],
                                               name="unique_sent_notification")]

    def __str__(self):
        return f"{self.kind} #{self.object_id} {self.date}"