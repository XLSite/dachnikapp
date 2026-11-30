from datetime import date, timedelta

from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils import timezone
from ninja import Router, Schema
from ninja.errors import HttpError

from apps.inventory.models import Preparation
from .models import Task
from .services import complete_task

router = Router(tags=["Работы"])

COLORS = {
    "planned": "#1976d2",
    "done": "#4caf50",
    "skipped": "#9e9e9e",
    "missing": "#ef6c00",   # запланировано, но не хватает препаратов
    "overdue": "#c62828",   # срок прошёл, работа не выполнена
}


class CalendarEventOut(Schema):
    """Формат, который FullCalendar понимает без преобразований"""
    id: int
    title: str
    start: date
    end: date | None = None      # в FullCalendar конец «исключающий»
    allDay: bool = True
    color: str
    editable: bool
    extendedProps: dict


class MoveIn(Schema):
    start: date
    end: date | None = None


def _stock_map() -> dict:
    """Остатки всех препаратов одним запросом: {id: остаток}"""
    return {p.pk: p.stock for p in Preparation.objects.with_stock()}


def _missing(task: Task, stock: dict) -> list[str]:
    return [tp.preparation.name for tp in task.taskpreparation_set.all()
            if stock.get(tp.preparation_id, 0) < tp.amount]


def _parse_day(value: str) -> date:
    try:
        return date.fromisoformat(value[:10])   # FullCalendar шлёт 2026-04-26T00:00:00+03:00
    except ValueError:
        raise HttpError(400, f"Неверная дата: {value}")


@router.get("/calendar", response=list[CalendarEventOut], summary="События для календаря")
def calendar(request, start: str, end: str):
    d1, d2 = _parse_day(start), _parse_day(end)
    tasks = (Task.objects
             .filter(start__lt=d2)
             .filter(Q(end__gte=d1) | Q(end__isnull=True, start__gte=d1))
             .prefetch_related("taskpreparation_set__preparation"))
    stock = _stock_map()
    today = timezone.localdate()
    events = []
    for t in tasks:
        planned = t.status == Task.Status.PLANNED
        missing = _missing(t, stock) if planned else []
        if planned and (t.end or t.start) < today:
            color, prefix = COLORS["overdue"], "❗ "
        elif missing:
            color, prefix = COLORS["missing"], "⚠️ "
        else:
            color = COLORS[t.status]
            prefix = "✓ " if t.status == Task.Status.DONE else ""
        events.append({
            "id": t.pk,
            "title": prefix + t.title,
            "start": t.start,
            "end": t.end + timedelta(days=1) if t.end and t.end > t.start else None,
            "color": color,
            "editable": planned,
            "extendedProps": {"kind": t.get_kind_display(), "status": t.status,
                              "missing": missing},
        })
    return events


@router.get("/{task_id}", response=dict, summary="Карточка работы")
def detail(request, task_id: int):
    task = get_object_or_404(Task, pk=task_id)
    stock = _stock_map()
    preps = []
    for tp in task.taskpreparation_set.select_related("preparation"):
        have = stock.get(tp.preparation_id, 0)
        preps.append({
            "name": tp.preparation.name, "dosage": tp.dosage,
            "amount": float(tp.amount), "unit": tp.preparation.unit,
            "stock": float(have), "enough": have >= tp.amount,
            "waiting_days": tp.preparation.waiting_days,
        })
    return {
        "id": task.pk, "title": task.title,
        "kind": task.get_kind_display(),
        "status": task.status, "status_display": task.get_status_display(),
        "start": task.start.isoformat(),
        "end": task.end.isoformat() if task.end else None,
        "notes": task.notes,
        "crop_types": [c.name for c in task.crop_types.all()],
        "plants": [str(p) for p in task.plants.all()],
        "plots": [p.name for p in task.plots.all()],
        "pests": [p.name for p in task.pests.all()],
        "diseases": [d.name for d in task.diseases.all()],
        "preparations": preps,
        "harvest_safe_from": (task.harvest_safe_from.isoformat()
                              if task.harvest_safe_from else None),
        "articles": [{"id": a.pk, "title": a.title,
                      "url": reverse("admin:knowledge_article_change", args=[a.pk])}
                     for a in task.articles.all()],
        "admin_url": reverse("admin:tasks_task_change", args=[task.pk]),
    }


@router.post("/{task_id}/complete", summary="Выполнить и списать препараты")
def complete(request, task_id: int):
    get_object_or_404(Task, pk=task_id)
    try:
        complete_task(task_id)
    except ValueError as e:
        raise HttpError(400, str(e))
    return {"ok": True}


@router.post("/{task_id}/skip", summary="Пропустить работу")
def skip(request, task_id: int):
    task = get_object_or_404(Task, pk=task_id)
    if task.status != Task.Status.PLANNED:
        raise HttpError(400, "Работа уже не в статусе «Запланировано»")
    task.status = Task.Status.SKIPPED
    task.save(update_fields=["status"])
    return {"ok": True}


@router.post("/{task_id}/move", summary="Перенести работу (drag-and-drop)")
def move(request, task_id: int, data: MoveIn):
    task = get_object_or_404(Task, pk=task_id)
    if task.status != Task.Status.PLANNED:
        raise HttpError(400, "Переносить можно только запланированные работы")
    if data.end and data.end < data.start:
        raise HttpError(400, "Конец срока раньше начала")
    task.start, task.end = data.start, data.end
    task.save(update_fields=["start", "end"])
    return {"ok": True}