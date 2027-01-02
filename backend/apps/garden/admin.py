from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from django.db import models
from unfold.contrib.forms.widgets import WysiwygWidget

from apps.knowledge.mixins import LinkedArticlesMixin
from .models import CropType, Disease, Pest, Plant, Plot


def thumbnail(image, size=48):
    if not image:
        return "—"
    return format_html(
        '<img src="{}" style="width:{}px;height:{}px;object-fit:cover;border-radius:6px">',
        image.url, size, size)


@admin.register(Plot)
class PlotAdmin(ModelAdmin):
    search_fields = ("name",)
    list_display = ("name", "description")
    formfield_overrides = {models.TextField: {"widget": WysiwygWidget}}


@admin.register(CropType)
class CropTypeAdmin(LinkedArticlesMixin, ModelAdmin):
    list_display = ("preview", "name", "category")
    list_display_links = ("preview", "name")
    list_filter = ("category",)
    search_fields = ("name",)
    readonly_fields = ("linked_articles",)
    formfield_overrides = {models.TextField: {"widget": WysiwygWidget}}

    @admin.display(description="")
    def preview(self, obj):
        return thumbnail(obj.image)


@admin.register(Plant)
class PlantAdmin(ModelAdmin):
    list_display = ("preview", "crop_type", "variety", "plot", "quantity", "planted_at", "status")
    list_display_links = ("preview", "crop_type")
    list_filter = ("status", "crop_type", "plot")
    search_fields = ("variety", "crop_type__name", "notes")
    autocomplete_fields = ("crop_type", "plot")
    date_hierarchy = "planted_at"
    list_select_related = ("crop_type", "plot")
    formfield_overrides = {models.TextField: {"widget": WysiwygWidget}}

    @admin.display(description="")
    def preview(self, obj):
        return thumbnail(obj.photo)


class ThreatAdmin(LinkedArticlesMixin, ModelAdmin):
    search_fields = ("name", "latin_name")
    filter_horizontal = ("crop_types",)
    readonly_fields = ("linked_articles",)
    formfield_overrides = {models.TextField: {"widget": WysiwygWidget}}

    @admin.display(description="")
    def preview(self, obj):
        return thumbnail(obj.image)


@admin.register(Pest)
class PestAdmin(ThreatAdmin):
    list_display = ("preview", "name", "latin_name")
    list_display_links = ("preview", "name")


@admin.register(Disease)
class DiseaseAdmin(ThreatAdmin):
    list_display = ("preview", "name", "kind")
    list_display_links = ("preview", "name")
    list_filter = ("kind",)