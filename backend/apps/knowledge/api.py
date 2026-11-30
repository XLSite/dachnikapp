import html
import re

from django.db import connection, transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.html import strip_tags
from ninja import Router, Schema
from ninja.errors import HttpError

from apps.garden.models import CropType, Disease, Pest
from apps.inventory.models import Preparation
from apps.tasks.models import Task
from .models import Article, Tag

router = Router(tags=["База знаний"])

# поле связи у статьи -> какой атрибут объекта показывать как название
LINK_FIELDS = {
    "crop_types": "name",
    "pests": "name",
    "diseases": "name",
    "preparations": "name",
    "tasks": "title",
}

# тип в URL -> (модель, подпись)
KINDS = {
    "crop": (CropType, "Культура"),
    "pest": (Pest, "Вредитель"),
    "disease": (Disease, "Болезнь"),
    "preparation": (Preparation, "Препарат"),
    "task": (Task, "Работа"),
    "article": (Article, "Статья"),
}


def _is_pg() -> bool:
    return connection.vendor == "postgresql"


def _plain(text: str) -> str:
    """HTML из редактора -> обычный текст"""
    return re.sub(r"\s+", " ", html.unescape(strip_tags(text or ""))).strip()


def _snippet(article: Article, q: str, size: int = 220) -> str:
    """Фрагмент текста вокруг первого найденного слова"""
    text = _plain(article.body) or article.summary
    if not text:
        return ""
    low = text.casefold()
    pos = min((p for p in (low.find(w) for w in q.casefold().split()) if p >= 0), default=-1)
    if pos < 0:
        return text[:size] + ("…" if len(text) > size else "")
    start = max(0, pos - size // 3)
    chunk = text[start:start + size]
    return ("…" if start else "") + chunk + ("…" if start + size < len(text) else "")


def _ranked_ids(qs, q: str) -> list[int]:
    """id статей, подходящих под запрос, от самых релевантных"""
    q = q.strip()
    if not q:
        return list(qs.order_by("title").values_list("pk", flat=True))

    if _is_pg():
        from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
        vector = (SearchVector("title", weight="A", config="russian")
                  + SearchVector("summary", weight="B", config="russian")
                  + SearchVector("body", weight="C", config="russian"))
        query = SearchQuery(q, config="russian", search_type="websearch")
        rows = (qs.annotate(rank=SearchRank(vector, query))
                .filter(Q(rank__gt=0) | Q(title__icontains=q))
                .order_by("-rank", "title")
                .values_list("pk", flat=True))
        return list(dict.fromkeys(rows))       # без повторов, порядок сохранён

    # SQLite: поиск по словам в Python (регистронезависимый для кириллицы)
    words = q.casefold().split()
    hits = []
    tags = {}
    for a_id, name in Article.objects.values_list("pk", "tags__name"):
        if name:
            tags.setdefault(a_id, []).append(name.casefold())
    for pk, title, summary, body in qs.values_list("pk", "title", "summary", "body").distinct():
        t, s, b = title.casefold(), summary.casefold(), _plain(body).casefold()
        extra = " ".join(tags.get(pk, []))
        if all(w in t or w in s or w in b or w in extra for w in words):
            score = (sum(3 for w in words if w in t) + sum(2 for w in words if w in s)
                     + sum(1 for w in words if w in b))
            hits.append((-score, title.casefold(), pk))
    hits.sort()
    return [pk for _, _, pk in hits]


def _match(qs, q: str, fields: list[str], limit: int) -> list:
    """Простой поиск по подстроке в нескольких полях"""
    if _is_pg():
        cond = Q()
        for f in fields:
            cond |= Q(**{f"{f}__icontains": q})
        return list(qs.filter(cond)[:limit])
    q = q.casefold()
    found = []
    for obj in qs:
        if any(q in str(getattr(obj, f, "") or "").casefold() for f in fields):
            found.append(obj)
            if len(found) >= limit:
                break
    return found


def _admin_url(obj) -> str:
    m = obj._meta
    return reverse(f"admin:{m.app_label}_{m.model_name}_change", args=[obj.pk])


def _links(article: Article) -> dict:
    return {f: [{"id": o.pk, "name": getattr(o, attr)} for o in getattr(article, f).all()]
            for f, attr in LINK_FIELDS.items()}


def _item(article: Article, q: str = "") -> dict:
    return {
        "id": article.pk,
        "title": article.title,
        "summary": article.summary,
        "snippet": _snippet(article, q) if q else "",
        "tags": [t.name for t in article.tags.all()],
        "updated_at": article.updated_at.isoformat(),
    }


def _detail(article: Article) -> dict:
    return {
        **_item(article),
        "body": article.body,                 # HTML из редактора
        "created_at": article.created_at.isoformat(),
        "links": _links(article),
        "related": [{"id": a.pk, "title": a.title} for a in article.related.all()],
        "admin_url": _admin_url(article),
    }


# ----------------------------- Статьи -----------------------------

class ArticleIn(Schema):
    title: str
    summary: str = ""
    body: str = ""
    tags: list[str] = []            # названия; несуществующие создаются
    crop_types: list[int] = []
    pests: list[int] = []
    diseases: list[int] = []
    preparations: list[int] = []
    tasks: list[int] = []
    related: list[int] = []


@router.get("/articles", response=dict, summary="Список статей и поиск")
def articles(request, q: str = "", tag: str | None = None,
             crop: int | None = None, pest: int | None = None,
             disease: int | None = None, preparation: int | None = None,
             task: int | None = None, limit: int = 20, offset: int = 0):
    limit = min(max(limit, 1), 100)
    offset = max(offset, 0)

    qs = Article.objects.all()
    if tag:
        qs = qs.filter(tags__name=tag)
    if crop:
        qs = qs.filter(crop_types=crop)
    if pest:
        qs = qs.filter(pests=pest)
    if disease:
        qs = qs.filter(diseases=disease)
    if preparation:
        qs = qs.filter(preparations=preparation)
    if task:
        qs = qs.filter(tasks=task)

    ids = _ranked_ids(qs.distinct(), q)
    page = ids[offset:offset + limit]
    by_id = {a.pk: a for a in Article.objects.filter(pk__in=page).prefetch_related("tags")}
    return {
        "count": len(ids),
        "items": [_item(by_id[i], q.strip()) for i in page if i in by_id],
    }


@router.get("/articles/{article_id}", response=dict, summary="Статья целиком")
def article_detail(request, article_id: int):
    article = get_object_or_404(
        Article.objects.prefetch_related("tags", "related", *LINK_FIELDS), pk=article_id)
    return _detail(article)


def _save(article: Article, data: ArticleIn) -> Article:
    title = data.title.strip()
    if not title:
        raise HttpError(400, "Заголовок не может быть пустым")
    with transaction.atomic():
        article.title = title
        article.summary = data.summary.strip()
        article.body = data.body
        article.save()
        names = dict.fromkeys(n.strip() for n in data.tags if n.strip())
        article.tags.set([Tag.objects.get_or_create(name=n)[0] for n in names])
        for field in LINK_FIELDS:
            model = Article._meta.get_field(field).related_model
            getattr(article, field).set(model.objects.filter(pk__in=getattr(data, field)))
        article.related.set(Article.objects.filter(pk__in=data.related).exclude(pk=article.pk))
    return Article.objects.prefetch_related("tags", "related", *LINK_FIELDS).get(pk=article.pk)


@router.post("/articles", response={201: dict}, summary="Создать статью")
def article_create(request, data: ArticleIn):
    return 201, _detail(_save(Article(), data))


@router.put("/articles/{article_id}", response=dict, summary="Изменить статью")
def article_update(request, article_id: int, data: ArticleIn):
    return _detail(_save(get_object_or_404(Article, pk=article_id), data))


@router.delete("/articles/{article_id}", summary="Удалить статью")
def article_delete(request, article_id: int):
    get_object_or_404(Article, pk=article_id).delete()
    return {"ok": True}


@router.get("/tags", response=list[dict], summary="Теги")
def tags(request):
    return [{"id": t.pk, "name": t.name, "count": t.n}
            for t in Tag.objects.annotate(n=Count("articles")).order_by("name")]


# ------------------------- Общий поиск -------------------------

@router.get("/search", response=dict, summary="Поиск по всей базе")
def search(request, q: str, limit: int = 5):
    q = q.strip()
    if len(q) < 2:
        raise HttpError(400, "Запрос слишком короткий (минимум 2 символа)")
    limit = min(max(limit, 1), 20)

    results = []
    ids = _ranked_ids(Article.objects.all(), q)[:limit]
    by_id = {a.pk: a for a in Article.objects.filter(pk__in=ids).prefetch_related("tags")}
    for i in ids:
        a = by_id.get(i)
        if a:
            results.append({"type": "article", "type_display": "Статья", "id": a.pk,
                            "title": a.title, "subtitle": _snippet(a, q, 140),
                            "url": _admin_url(a)})

    sources = [
        ("preparation", Preparation.objects.all(),
         ["name", "active_substance", "manufacturer", "description"], "active_substance"),
        ("pest", Pest.objects.all(),
         ["name", "latin_name", "description", "symptoms"], "latin_name"),
        ("disease", Disease.objects.all(),
         ["name", "latin_name", "description", "symptoms"], "latin_name"),
        ("crop", CropType.objects.all(), ["name", "description"], "description"),
        ("task", Task.objects.all(), ["title", "notes"], "start"),
    ]
    for kind, qs, fields, sub in sources:
        label = KINDS[kind][1]
        for obj in _match(qs, q, fields, limit):
            title = obj.title if kind == "task" else obj.name
            results.append({"type": kind, "type_display": label, "id": obj.pk,
                            "title": title, "subtitle": str(getattr(obj, sub, "") or "")[:140],
                            "url": _admin_url(obj)})
    return {"query": q, "count": len(results), "results": results}


# ------------------------- Связанные статьи -------------------------

@router.get("/linked/{kind}/{obj_id}", response=list[dict],
            summary="Статьи, связанные с объектом")
def linked(request, kind: str, obj_id: int):
    if kind not in KINDS:
        raise HttpError(400, f"Неизвестный тип. Допустимо: {', '.join(KINDS)}")
    model = KINDS[kind][0]
    obj = get_object_or_404(model, pk=obj_id)
    qs = obj.related.all() if kind == "article" else obj.articles.all()
    return [_item(a) for a in qs.prefetch_related("tags").order_by("title")]