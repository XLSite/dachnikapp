from django.contrib import admin
from django.db import models
from unfold.admin import ModelAdmin
from unfold.contrib.forms.widgets import WysiwygWidget

from .models import Article, Tag


@admin.register(Tag)
class TagAdmin(ModelAdmin):
    search_fields = ("name",)


@admin.register(Article)
class ArticleAdmin(ModelAdmin):
    list_display = ("title", "summary", "updated_at")
    list_filter = ("tags", "crop_types", "pests", "diseases", "preparations")
    search_fields = ("title", "summary", "body")
    filter_horizontal = ("tags", "crop_types", "pests", "diseases",
                         "preparations", "tasks", "related")
    formfield_overrides = {models.TextField: {"widget": WysiwygWidget}}
    fieldsets = (
        (None, {"fields": ("title", "summary", "tags", "body")}),
        ("Связи", {"fields": ("crop_types", "pests", "diseases",
                              "preparations", "tasks", "related")}),
    )