from django.contrib import admin, messages
from unfold.admin import ModelAdmin, TabularInline
from unfold.decorators import display

from apps.knowledge.mixins import LinkedArticlesMixin
from .models import Task, TaskPreparation
from .services import complete_task


class TaskPreparationInline(TabularInline):
    model = TaskPreparation
    extra = 1
    autocomplete_fields = ("preparation",)
    fields = ("preparation", "dosage", "amount")


@admin.register(Task)
class TaskAdmin(LinkedArticlesMixin, ModelAdmin):
    list_display = ("title", "kind", "start", "end", "status_badge", "stock_check")
    list_filter = ("status", "kind", "crop_types", "pests", "diseases", "preparations")
    search_fields = ("title", "notes")
    date_hierarchy = "start"
    filter_horizontal = ("crop_types", "plants", "plots", "pests", "diseases")
    readonly_fields = ("done_at", "harvest_safe_from", "linked_articles")
    inlines = [TaskPreparationInline]
    actions = ["mark_done", "mark_skipped"]
    fieldsets = (
        ("Основное", {"fields": ("title", "kind", "status", ("start", "end"),
                                 "remind_days_before", "notes")}),
        ("Объекты работы", {"fields": ("crop_types", "plants", "plots", "pests", "diseases")}),
        ("Результат", {"fields": ("done_at", "harvest_safe_from")}),
        ("База знаний", {"fields": ("linked_articles",)}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("taskpreparation_set__preparation")

    @display(description="Статус", ordering="status", label={
        "Запланировано": "info", "Выполнено": "success", "Пропущено": "warning"})
    def status_badge(self, obj):
        return obj.get_status_display()

    @admin.display(description="Склад")
    def stock_check(self, obj):
        if obj.status != Task.Status.PLANNED:
            return "—"
        missing = obj.missing_preparations()
        return "⚠️ не хватает: " + ", ".join(p.name for p in missing) if missing else "✅"

    @admin.display(description="Собирать урожай с")
    def harvest_safe_from(self, obj):
        return obj.harvest_safe_from or "—"

    @admin.action(description="Отметить выполненными (списать препараты)")
    def mark_done(self, request, queryset):
        done = 0
        for task in queryset:
            try:
                complete_task(task.pk)
                done += 1
            except ValueError as e:
                self.message_user(request, str(e), messages.WARNING)
        if done:
            self.message_user(request, f"Выполнено работ: {done}", messages.SUCCESS)

    @admin.action(description="Отметить пропущенными")
    def mark_skipped(self, request, queryset):
        queryset.filter(status=Task.Status.PLANNED).update(status=Task.Status.SKIPPED)