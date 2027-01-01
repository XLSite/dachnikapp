from django.db.models import Count
from django.urls import reverse
from ninja import Router

from .models import CropType, Disease, Pest, Plant, Plot

router = Router(tags=["Сад"])


def _admin_url(obj) -> str:
    m = obj._meta
    return reverse(f"admin:{m.app_label}_{m.model_name}_change", args=[obj.pk])


def _img(field):
    return field.url if field else None


@router.get("/plots", response=list[dict], summary="Участки")
def plots(request):
    qs = Plot.objects.annotate(plants_count=Count("plants", distinct=True))
    return [{
        "id": p.pk, "name": p.name, "description": p.description,
        "plants_count": p.plants_count, "admin_url": _admin_url(p),
    } for p in qs]


@router.get("/plants", response=list[dict], summary="Растения")
def plants(request, plot: int | None = None):
    qs = Plant.objects.select_related("crop_type", "plot")
    if plot:
        qs = qs.filter(plot_id=plot)
    return [{
        "id": p.pk,
        "crop": p.crop_type.name,
        "variety": p.variety,
        "plot": p.plot.name if p.plot else None,
        "quantity": p.quantity,
        "planted_at": p.planted_at.isoformat() if p.planted_at else None,
        "status": p.status,
        "status_display": p.get_status_display(),
        "photo": _img(p.photo),
        "notes": p.notes,
        "admin_url": _admin_url(p),
    } for p in qs]


@router.get("/crops", response=list[dict], summary="Виды культур")
def crops(request):
    qs = (CropType.objects
          .annotate(plants_count=Count("plants", distinct=True))
          .prefetch_related("pests", "diseases"))
    return [{
        "id": c.pk, "name": c.name, "category": c.get_category_display(),
        "description": c.description, "image": _img(c.image),
        "plants_count": c.plants_count,
        "pests": [x.name for x in c.pests.all()],
        "diseases": [x.name for x in c.diseases.all()],
        "admin_url": _admin_url(c),
    } for c in qs]


@router.get("/pests", response=list[dict], summary="Вредители")
def pests(request):
    qs = Pest.objects.prefetch_related("crop_types")
    return [{
        "id": p.pk, "name": p.name, "latin_name": p.latin_name,
        "description": p.description, "symptoms": p.symptoms,
        "control_methods": p.control_methods, "image": _img(p.image),
        "crop_types": [c.name for c in p.crop_types.all()],
        "admin_url": _admin_url(p),
    } for p in qs]


@router.get("/diseases", response=list[dict], summary="Болезни")
def diseases(request):
    qs = Disease.objects.prefetch_related("crop_types")
    return [{
        "id": d.pk, "name": d.name, "latin_name": d.latin_name,
        "kind": d.get_kind_display(),
        "description": d.description, "symptoms": d.symptoms,
        "control_methods": d.control_methods, "image": _img(d.image),
        "crop_types": [c.name for c in d.crop_types.all()],
        "admin_url": _admin_url(d),
    } for d in qs]