from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html_join
from django.utils.safestring import mark_safe


class LinkedArticlesMixin:
    """Показывает в карточке объекта ссылки на связанные статьи.
    Класс админки должен добавить "linked_articles" в readonly_fields."""

    @admin.display(description="Статьи базы знаний")
    def linked_articles(self, obj):
        if not obj or not obj.pk:
            return "—"
        items = [(reverse("admin:knowledge_article_change", args=[a.pk]), a.title)
                 for a in obj.articles.all()]
        if not items:
            return "—"
        return format_html_join(mark_safe("<br>"), '<a href="{}">{}</a>', items)