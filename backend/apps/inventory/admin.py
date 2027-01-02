from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline
from django.db import models
from unfold.contrib.forms.widgets import WysiwygWidget

from apps.knowledge.mixins import LinkedArticlesMixin
from .models import Preparation, StockMovement


class StockMovementInline(TabularInline):
    model = StockMovement
    extra = 0
    fields = ("date", "type", "quantity", "price", "expires_at", "shop", "comment")
    ordering = ("-date",)


@admin.register(Preparation)
class PreparationAdmin(LinkedArticlesMixin, ModelAdmin):
    list_display = ("preview", "name", "kind", "stock_display", "min_stock", "waiting_days")
    list_display_links = ("preview", "name")
    list_filter = ("kind", "crop_types", "pests", "diseases")
    search_fields = ("name", "active_substance", "manufacturer")
    filter_horizontal = ("crop_types", "pests", "diseases")
    readonly_fields = ("linked_articles",)
    inlines = [StockMovementInline]
    fieldsets = (
        ("Основное", {"fields": ("name", "kind", "manufacturer", "active_substance", "image")}),
        ("Применение", {"fields": ("description", "usage", "waiting_days", "hazard_class",
                                   "crop_types", "pests", "diseases")}),
        ("Склад", {"fields": ("unit", "min_stock")}),
        ("База знаний", {"fields": ("linked_articles",)}),
    )
    formfield_overrides = {models.TextField: {"widget": WysiwygWidget}}

    def get_queryset(self, request):
        return super().get_queryset(request).with_stock()

    @admin.display(description="")
    def preview(self, obj):
        if not obj.image:
            return "—"
        return format_html('<img src="{}" style="width:48px;height:48px;'
                           'object-fit:cover;border-radius:6px">', obj.image.url)

    @admin.display(description="В наличии", ordering="stock")
    def stock_display(self, obj):
        text = f"{obj.stock:g} {obj.unit}"
        return f"⚠️ {text}" if obj.stock < obj.min_stock else text


@admin.register(StockMovement)
class StockMovementAdmin(ModelAdmin):
    list_display = ("date", "preparation", "type", "quantity", "price", "shop", "expires_at")
    list_filter = ("type", "preparation")
    search_fields = ("preparation__name", "shop", "comment")
    autocomplete_fields = ("preparation", "task")
    date_hierarchy = "date"
    list_select_related = ("preparation",)