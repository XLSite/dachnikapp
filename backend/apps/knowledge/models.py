from django.db import models


class Tag(models.Model):
    name = models.CharField("Тег", max_length=100, unique=True)

    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Article(models.Model):
    title = models.CharField("Заголовок", max_length=300)
    summary = models.CharField("Краткое описание", max_length=500, blank=True)
    body = models.TextField("Текст", blank=True)
    tags = models.ManyToManyField(Tag, verbose_name="Теги", blank=True, related_name="articles")

    # Связи с остальными справочниками
    crop_types = models.ManyToManyField("garden.CropType", verbose_name="Виды культур",
                                        blank=True, related_name="articles")
    pests = models.ManyToManyField("garden.Pest", verbose_name="Вредители",
                                   blank=True, related_name="articles")
    diseases = models.ManyToManyField("garden.Disease", verbose_name="Болезни",
                                      blank=True, related_name="articles")
    preparations = models.ManyToManyField("inventory.Preparation", verbose_name="Препараты",
                                          blank=True, related_name="articles")
    tasks = models.ManyToManyField("tasks.Task", verbose_name="Работы",
                                   blank=True, related_name="articles")
    related = models.ManyToManyField("self", verbose_name="Связанные статьи", blank=True)

    created_at = models.DateTimeField("Создана", auto_now_add=True)
    updated_at = models.DateTimeField("Изменена", auto_now=True)

    class Meta:
        verbose_name = "Статья"
        verbose_name_plural = "Статьи"
        ordering = ["title"]

    def __str__(self):
        return self.title