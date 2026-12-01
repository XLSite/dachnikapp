from datetime import timedelta
from html import escape as esc

from celery import shared_task
from django.db.models import Q
from django.utils import timezone

from apps.inventory.api import _demand
from apps.inventory.models import Preparation, StockMovement
from apps.tasks.api import _missing, _stock_map
from apps.tasks.models import Task

from .channels import notify
from .models import NotificationSettings, SentNotification


def _unsent(kind: str, ids: list[int], day) -> set[int]:
    done = set(SentNotification.objects.filter(kind=kind, date=day, object_id__in=ids)
               .values_list("object_id", flat=True))
    return set(ids) - done


def _mark(kind: str, ids, day):
    SentNotification.objects.bulk_create(
        [SentNotification(kind=kind, object_id=i, date=day) for i in ids],
        ignore_conflicts=True)


def _planned():
    return (Task.objects.filter(status=Task.Status.PLANNED)
            .prefetch_related("taskpreparation_set__preparation"))


def _when(task: Task, today) -> str:
    days = (task.start - today).days
    return "сегодня" if days == 0 else "завтра" if days == 1 else f"через {days} дн."


@shared_task
def remind_upcoming() -> int:
    today = timezone.localdate()
    candidates = [
        t for t in _planned().filter(start__gte=today, start__lte=today + timedelta(days=30))
        if today in (t.start - timedelta(days=t.remind_days_before), t.start)]
    fresh = _unsent("upcoming", [t.pk for t in candidates], today)
    tasks = [t for t in candidates if t.pk in fresh]
    if not tasks:
        return 0

    stock = _stock_map()
    lines = ["🌱 <b>Предстоящие работы</b>"]
    for t in tasks:
        lines.append(f"\n• <b>{t.start:%d.%m}</b> ({_when(t, today)}) — {esc(t.title)}")
        missing = _missing(t, stock)
        if missing:
            lines.append(f"   ⚠️ не хватает: {esc(', '.join(missing))}")

    if notify("Дачник: предстоящие работы", "\n".join(lines)):
        _mark("upcoming", fresh, today)
        return len(tasks)
    return 0


@shared_task
def remind_overdue() -> int:
    today = timezone.localdate()
    since = today - timedelta(days=14)
    tasks = list(_planned().filter(
        Q(end__lt=today, end__gte=since) | Q(end__isnull=True, start__lt=today, start__gte=since)
    ).order_by("start"))
    fresh = _unsent("overdue", [t.pk for t in tasks], today)
    tasks = [t for t in tasks if t.pk in fresh]
    if not tasks:
        return 0

    lines = ["❗ <b>Просроченные работы</b>"]
    lines += [f"• до {(t.end or t.start):%d.%m} — {esc(t.title)}" for t in tasks]

    if notify("Дачник: просроченные работы", "\n".join(lines)):
        _mark("overdue", fresh, today)
        return len(tasks)
    return 0


@shared_task
def check_shortage() -> int:
    today = timezone.localdate()
    if not _unsent("shortage", [0], today):
        return 0
    days = NotificationSettings.get().shortage_horizon_days
    items = [r for r in _demand(today + timedelta(days=days)) if r["to_buy"] > 0]
    if not items:
        return 0

    lines = [f"🛒 <b>Список покупок на {days} дн.</b>"]
    total = 0
    for r in items:
        cost = f" (≈ {r['cost']:g} ₽)" if r["cost"] else ""
        total += r["cost"] or 0
        lines.append(f"• {esc(r['name'])} — {r['to_buy']:g} {esc(r['unit'])}{cost}")
    if total:
        lines.append(f"\nИтого ≈ {total:g} ₽")

    if notify("Дачник: список покупок", "\n".join(lines)):
        _mark("shortage", [0], today)
        return len(items)
    return 0


@shared_task
def check_expiring() -> int:
    today = timezone.localdate()
    if not _unsent("expiring", [0], today):
        return 0
    limit = today + timedelta(days=30)

    latest = {}   # последняя партия с указанным сроком по каждому препарату
    batches = (StockMovement.objects
               .filter(type=StockMovement.Type.IN, expires_at__isnull=False)
               .order_by("-date", "-id"))
    for m in batches:
        latest.setdefault(m.preparation_id, m.expires_at)

    stock = {p.pk: p for p in Preparation.objects.with_stock()}
    rows = sorted(((exp, stock[pk]) for pk, exp in latest.items()
                   if exp <= limit and pk in stock and stock[pk].stock > 0),
                  key=lambda r: (r[0], r[1].name))
    if not rows:
        return 0

    lines = ["⏳ <b>Истекает срок годности</b>"]
    for exp, p in rows:
        mark = "❌ просрочен" if exp < today else "до"
        lines.append(f"• {esc(p.name)} — {mark} {exp:%d.%m.%Y} (остаток {p.stock:g} {esc(p.unit)})")

    if notify("Дачник: сроки годности", "\n".join(lines), link_path="/admin/inventory/preparation/"):
        _mark("expiring", [0], today)
        return len(rows)
    return 0