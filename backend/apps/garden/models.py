from django.db import models


class Plot(models.Model):
    """Участок или грядка"""
    name = models.CharField("Название", max_length=200, unique=True)
    description = models.TextField("Описание", blank=True)

    class Meta:
        verbose_name = "Участок"
        verbose_name_plural = "Участки"
        ordering = ["name"]

    def __str__(self):
        return self.name


class CropType(models.Model):
    """Вид культуры: яблоня, груша, томат..."""

    class Category(models.TextChoices):
        FRUIT_TREE = "fruit_tree", "Плодовое дерево"
        BERRY = "berry", "Ягодный кустарник"
        VEGETABLE = "vegetable", "Овощ"
        GREENS = "greens", "Зелень"
        FLOWER = "flower", "Цветы"
        LAWN = "lawn", "Газон"
        OTHER = "other", "Прочее"

    name = models.CharField("Название", max_length=200, unique=True)
    category = models.CharField("Категория", max_length=20,
                                choices=Category.choices, default=Category.OTHER)
    description = models.TextField("Описание", blank=True)
    image = models.ImageField("Изображение", upload_to="crops/%Y/%m/", blank=True)

    class Meta:
        verbose_name = "Вид культуры"
        verbose_name_plural = "Виды культур"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Plant(models.Model):
    """Конкретное растение (или группа одинаковых) в саду"""

    class Status(models.TextChoices):
        ALIVE = "alive", "Растёт"
        SICK = "sick", "Болеет"
        REMOVED = "removed", "Удалено"

    crop_type = models.ForeignKey(CropType, verbose_name="Вид культуры",
                                  on_delete=models.PROTECT, related_name="plants")
    variety = models.CharField("Сорт", max_length=200, blank=True)
    plot = models.ForeignKey(Plot, verbose_name="Участок", null=True, blank=True,
                             on_delete=models.SET_NULL, related_name="plants")
    quantity = models.PositiveIntegerField("Количество", default=1)
    planted_at = models.DateField("Дата посадки", null=True, blank=True)
    status = models.CharField("Состояние", max_length=10,
                              choices=Status.choices, default=Status.ALIVE)
    photo = models.ImageField("Фото", upload_to="plants/%Y/%m/", blank=True)
    notes = models.TextField("Заметки", blank=True)

    class Meta:
        verbose_name = "Растение"
        verbose_name_plural = "Растения"
        ordering = ["crop_type__name", "variety"]

    def __str__(self):
        return f"{self.crop_type} «{self.variety}»" if self.variety else str(self.crop_type)


class Threat(models.Model):
    """Общая основа для вредителей и болезней"""
    name = models.CharField("Название", max_length=200, unique=True)
    latin_name = models.CharField("Латинское название", max_length=200, blank=True)
    description = models.TextField("Описание", blank=True)
    symptoms = models.TextField("Признаки поражения", blank=True)
    control_methods = models.TextField("Меры борьбы", blank=True)
    image = models.ImageField("Изображение", upload_to="threats/%Y/%m/", blank=True)

    class Meta:
        abstract = True
        ordering = ["name"]

    def __str__(self):
        return self.name


class Pest(Threat):
    crop_types = models.ManyToManyField(CropType, verbose_name="Поражаемые культуры",
                                        blank=True, related_name="pests")

    class Meta(Threat.Meta):
        verbose_name = "Вредитель"
        verbose_name_plural = "Вредители"


class Disease(Threat):
    class Kind(models.TextChoices):
        FUNGAL = "fungal", "Грибковая"
        BACTERIAL = "bacterial", "Бактериальная"
        VIRAL = "viral", "Вирусная"
        PHYSIO = "physio", "Физиологическая"
        OTHER = "other", "Прочая"

    kind = models.CharField("Тип", max_length=12, choices=Kind.choices, default=Kind.OTHER)
    crop_types = models.ManyToManyField(CropType, verbose_name="Поражаемые культуры",
                                        blank=True, related_name="diseases")

    class Meta(Threat.Meta):
        verbose_name = "Болезнь"
        verbose_name_plural = "Болезни"
