from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import models


class Task(models.Model):
    class Kind(models.TextChoices):
        SPRAYING = "spraying", "Обработка (опрыскивание)"
        FERTILIZING = "fertilizing", "Подкормка"
        PRUNING = "pruning", "Обрезка / формирование"
        PLANTING = "planting", "Посадка / пересадка"
        WATERING = "watering", "Полив"
        WEEDING = "weeding", "Прополка / рыхление"
        HARVEST = "harvest", "Сбор урожая"
        OTHER = "other", "Прочее"

    class Status(models.TextChoices):
        PLANNED = "planned", "Запланировано"
        DONE = "done", "Выполнено"
        SKIPPED = "skipped", "Пропущено"

    title = models.CharField("Название", max_length=200)
    kind = models.CharField("Вид работы", max_length=20, choices=Kind.choices, default=Kind.SPRAYING)
    status = models.CharField("Статус", max_length=10, choices=Status.choices, default=Status.PLANNED)
    start = models.DateField("Начало срока")
    end = models.DateField("Конец срока", null=True, blank=True,
                           help_text="Если работу можно выполнить в течение «окна» дат")
    notes = models.TextField("Заметки", blank=True)

    crop_types = models.ManyToManyField("garden.CropType", verbose_name="Виды культур",
                                        blank=True, related_name="tasks")
    plants = models.ManyToManyField("garden.Plant", verbose_name="Конкретные растения",
                                    blank=True, related_name="tasks")
    plots = models.ManyToManyField("garden.Plot", verbose_name="Участки",
                                   blank=True, related_name="tasks")
    pests = models.ManyToManyField("garden.Pest", verbose_name="Вредители",
                                   blank=True, related_name="tasks")
    diseases = models.ManyToManyField("garden.Disease", verbose_name="Болезни",
                                      blank=True, related_name="tasks")
    preparations = models.ManyToManyField("inventory.Preparation", verbose_name="Препараты",
                                          through="TaskPreparation", blank=True,
                                          related_name="tasks")

    remind_days_before = models.PositiveSmallIntegerField("Напомнить за (дней)", default=1)
    done_at = models.DateTimeField("Выполнено", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Работа"
        verbose_name_plural = "Работы"
        ordering = ["start"]

    def __str__(self):
        return f"{self.start:%d.%m.%Y} — {self.title}"

    def clean(self):
        if self.end and self.end < self.start:
            raise ValidationError({"end": "Конец срока раньше начала"})

    @property
    def harvest_safe_from(self):
        """Дата, с которой можно собирать урожай (по сроку ожидания препаратов)"""
        if not self.done_at:
            return None
        days = max((p.waiting_days or 0 for p in self.preparations.all()), default=0)
        return self.done_at.date() + timedelta(days=days) if days else None

    def missing_preparations(self):
        """Препараты, которых на складе не хватает для этой работы"""
        return [tp.preparation for tp in self.taskpreparation_set.select_related("preparation")
                if tp.preparation.current_stock < tp.amount]


class TaskPreparation(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    preparation = models.ForeignKey("inventory.Preparation", verbose_name="Препарат",
                                    on_delete=models.PROTECT)
    dosage = models.CharField("Дозировка", max_length=100, blank=True,
                              help_text="Например: 10 мл на 10 л воды")
    amount = models.DecimalField("Плановый расход", max_digits=10, decimal_places=2,
                                 help_text="В единицах учёта препарата (мл, г...)")

    class Meta:
        verbose_name = "Препарат в работе"
        verbose_name_plural = "Препараты в работе"
        constraints = [models.UniqueConstraint(fields=["task", "preparation"],
                                               name="unique_task_preparation")]

    def __str__(self):
        return f"{self.preparation} — {self.amount}"