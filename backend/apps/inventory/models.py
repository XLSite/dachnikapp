from decimal import Decimal

from django.db import models
from django.db.models import Q, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone


class PreparationQuerySet(models.QuerySet):
    def with_stock(self):
        """Добавляет поле stock: приход + корректировки − расход"""
        zero = Decimal("0")
        return self.annotate(
            stock=Coalesce(Sum("movements__quantity",
                               filter=~Q(movements__type="out")), zero)
            - Coalesce(Sum("movements__quantity",
                           filter=Q(movements__type="out")), zero)
        )


class Preparation(models.Model):
    class Kind(models.TextChoices):
        FUNGICIDE = "fungicide", "Фунгицид"
        INSECTICIDE = "insecticide", "Инсектицид"
        ACARICIDE = "acaricide", "Акарицид"
        HERBICIDE = "herbicide", "Гербицид"
        FERTILIZER = "fertilizer", "Удобрение"
        STIMULATOR = "stimulator", "Стимулятор роста"
        BIO = "bio", "Биопрепарат"
        OTHER = "other", "Прочее"

    class Unit(models.TextChoices):
        ML = "мл", "мл"
        L = "л", "л"
        G = "г", "г"
        KG = "кг", "кг"
        PCS = "шт", "шт"

    name = models.CharField("Название", max_length=200, unique=True)
    kind = models.CharField("Тип", max_length=20, choices=Kind.choices, default=Kind.OTHER)
    manufacturer = models.CharField("Производитель", max_length=200, blank=True)
    active_substance = models.CharField("Действующее вещество", max_length=300, blank=True)
    unit = models.CharField("Единица учёта", max_length=5, choices=Unit.choices, default=Unit.ML)
    description = models.TextField("Описание", blank=True)
    usage = models.TextField("Способ применения и дозировка", blank=True)
    waiting_days = models.PositiveSmallIntegerField(
        "Срок ожидания, дней", null=True, blank=True,
        help_text="Через сколько дней после обработки можно собирать урожай")
    hazard_class = models.PositiveSmallIntegerField("Класс опасности", null=True, blank=True)
    min_stock = models.DecimalField("Неснижаемый остаток", max_digits=10, decimal_places=2,
                                    default=0, help_text="Ниже этого значения придёт напоминание")
    image = models.ImageField("Фото упаковки", upload_to="preparations/%Y/%m/", blank=True)

    crop_types = models.ManyToManyField("garden.CropType", verbose_name="Для культур",
                                        blank=True, related_name="preparations")
    pests = models.ManyToManyField("garden.Pest", verbose_name="Против вредителей",
                                   blank=True, related_name="preparations")
    diseases = models.ManyToManyField("garden.Disease", verbose_name="Против болезней",
                                      blank=True, related_name="preparations")

    objects = PreparationQuerySet.as_manager()

    class Meta:
        verbose_name = "Препарат"
        verbose_name_plural = "Препараты"
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def current_stock(self):
        if hasattr(self, "stock"):          # значение уже посчитано запросом
            return self.stock
        return Preparation.objects.with_stock().get(pk=self.pk).stock

    @property
    def is_low(self):
        return self.current_stock < self.min_stock


class StockMovement(models.Model):
    """Журнал склада: остаток = приход + корректировки − расход"""

    class Type(models.TextChoices):
        IN = "in", "Приход (покупка)"
        OUT = "out", "Расход"
        ADJUST = "adjust", "Корректировка (+/−)"

    preparation = models.ForeignKey(Preparation, verbose_name="Препарат",
                                    on_delete=models.CASCADE, related_name="movements")
    type = models.CharField("Операция", max_length=10, choices=Type.choices, default=Type.IN)
    quantity = models.DecimalField("Количество", max_digits=10, decimal_places=2,
                                   help_text="Для корректировки можно указать отрицательное число")
    price = models.DecimalField("Цена за всё количество, ₽", max_digits=10, decimal_places=2,
                                null=True, blank=True)
    date = models.DateField("Дата", default=timezone.localdate)
    expires_at = models.DateField("Годен до", null=True, blank=True)
    shop = models.CharField("Магазин", max_length=200, blank=True)
    task = models.ForeignKey("tasks.Task", verbose_name="Работа", null=True, blank=True,
                             on_delete=models.SET_NULL, related_name="movements")
    comment = models.CharField("Комментарий", max_length=300, blank=True)

    class Meta:
        verbose_name = "Движение по складу"
        verbose_name_plural = "Движения по складу"
        ordering = ["-date", "-id"]

    def __str__(self):
        return f"{self.get_type_display()}: {self.preparation} {self.quantity}"