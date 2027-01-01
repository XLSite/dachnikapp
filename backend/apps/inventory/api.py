from datetime import date, timedelta
from decimal import Decimal

from django.db.models import Count, Min, Sum
from django.utils import timezone
from django.shortcuts import get_object_or_404
from ninja import Router, Schema
from ninja.errors import HttpError
from django.urls import reverse

from apps.tasks.models import Task, TaskPreparation
from .models import Preparation, StockMovement

router = Router(tags=["Препараты и склад"])

ZERO = Decimal("0")


def _unit_prices() -> dict:
    """Цена за единицу по последней покупке: {id препарата: цена}"""
    prices = {}
    movements = (StockMovement.objects
                 .filter(type=StockMovement.Type.IN, price__isnull=False, quantity__gt=0)
                 .order_by("-date", "-id"))
    for m in movements:
        prices.setdefault(m.preparation_id, m.price / m.quantity)
    return prices


def _demand(until: date) -> list[dict]:
    planned = {
        r["preparation"]: r for r in
        TaskPreparation.objects
        .filter(task__status=Task.Status.PLANNED, task__start__lte=until)
        .values("preparation")
        .annotate(total=Sum("amount"), first=Min("task__start"),
                  tasks=Count("task", distinct=True))
    }
    prices = _unit_prices()
    rows = []
    for p in Preparation.objects.with_stock():
        row = planned.get(p.pk)
        need = row["total"] if row else ZERO
        if need == 0 and p.stock >= p.min_stock:
            continue                                 # закупка не нужна, в работах не участвует
        for_tasks = max(need - p.stock, ZERO)        # не хватает именно на работы
        to_buy = max(need + p.min_stock - p.stock, ZERO)   # с учётом неснижаемого остатка
        price = prices.get(p.pk)
        rows.append({
            "id": p.pk, "name": p.name, "kind": p.get_kind_display(), "unit": p.unit,
            "stock": float(p.stock), "min_stock": float(p.min_stock),
            "planned": float(need), "tasks": row["tasks"] if row else 0,
            "needed_by": row["first"].isoformat() if row else None,
            "shortage_for_tasks": float(for_tasks),
            "to_buy": float(to_buy),
            "unit_price": round(float(price), 2) if price else None,
            "cost": round(float(to_buy * price), 2) if price else None,
        })
    rows.sort(key=lambda r: (r["needed_by"] or "9999", r["name"]))
    return rows


def _until(value: date | None) -> date:
    until = value or timezone.localdate() + timedelta(days=30)
    if until < timezone.localdate() - timedelta(days=366):
        raise HttpError(400, "Дата слишком далеко в прошлом")
    return until


@router.get("/preparations", response=list[dict], summary="Препараты с остатками")
def preparations(request):
    return [{"id": p.pk, "name": p.name, "kind": p.get_kind_display(), "unit": p.unit,
             "stock": float(p.stock), "min_stock": float(p.min_stock),
             "is_low": p.stock < p.min_stock, "waiting_days": p.waiting_days}
            for p in Preparation.objects.with_stock()]


@router.get("/demand", response=dict, summary="Потребность в препаратах до даты")
def demand(request, until: date | None = None):
    until = _until(until)
    return {"until": until.isoformat(), "items": _demand(until)}


@router.get("/shopping-list", response=dict, summary="Список покупок до даты")
def shopping_list(request, until: date | None = None):
    until = _until(until)
    items = [r for r in _demand(until) if r["to_buy"] > 0]
    return {
        "until": until.isoformat(),
        "items": items,
        "total_cost": round(sum(r["cost"] or 0 for r in items), 2),
        "without_price": [r["name"] for r in items if r["cost"] is None],
    }

class MovementIn(Schema):
    preparation_id: int
    type: str = "in"                 # in | out | adjust
    quantity: Decimal
    price: Decimal | None = None     # за всё количество
    on_date: date | None = None
    expires_at: date | None = None
    shop: str = ""
    comment: str = ""


@router.post("/movements", response={201: dict}, summary="Приход, расход или корректировка")
def add_movement(request, data: MovementIn):
    prep = get_object_or_404(Preparation, pk=data.preparation_id)
    if data.type not in StockMovement.Type.values:
        raise HttpError(400, "Неизвестный тип операции")
    if data.type == StockMovement.Type.ADJUST:
        if data.quantity == 0:
            raise HttpError(400, "Корректировка не может быть нулевой")
    elif data.quantity <= 0:
        raise HttpError(400, "Количество должно быть больше нуля")
    m = StockMovement.objects.create(
        preparation=prep, type=data.type, quantity=data.quantity, price=data.price,
        date=data.on_date or timezone.localdate(), expires_at=data.expires_at,
        shop=data.shop.strip(), comment=data.comment.strip())
    stock = Preparation.objects.with_stock().get(pk=prep.pk).stock
    return 201, {"id": m.pk, "stock": float(stock)}

@router.get("/preparations/{prep_id}", response=dict, summary="Карточка препарата")
def preparation_detail(request, prep_id: int):
    p = get_object_or_404(
        Preparation.objects.with_stock().prefetch_related("crop_types", "pests", "diseases"),
        pk=prep_id)
    prices = _unit_prices()
    movements = p.movements.select_related("task").order_by("-date", "-id")[:10]
    return {
        "id": p.pk, "name": p.name, "kind": p.get_kind_display(),
        "manufacturer": p.manufacturer, "active_substance": p.active_substance,
        "unit": p.unit, "description": p.description, "usage": p.usage,
        "waiting_days": p.waiting_days, "hazard_class": p.hazard_class,
        "image": p.image.url if p.image else None,
        "stock": float(p.stock), "min_stock": float(p.min_stock),
        "is_low": p.stock < p.min_stock,
        "unit_price": round(float(prices[p.pk]), 2) if p.pk in prices else None,
        "crop_types": [c.name for c in p.crop_types.all()],
        "pests": [x.name for x in p.pests.all()],
        "diseases": [x.name for x in p.diseases.all()],
        "movements": [{
            "date": m.date.isoformat(), "type": m.get_type_display(),
            "quantity": float(m.quantity),
            "price": float(m.price) if m.price is not None else None,
            "shop": m.shop,
            "expires_at": m.expires_at.isoformat() if m.expires_at else None,
            "task": m.task.title if m.task else None,
        } for m in movements],
        "admin_url": reverse("admin:inventory_preparation_change", args=[p.pk]),
    }