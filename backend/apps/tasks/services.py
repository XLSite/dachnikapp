from django.db import transaction
from django.utils import timezone

from apps.inventory.models import StockMovement
from .models import Task


@transaction.atomic
def complete_task(task_id):
    """Отмечает работу выполненной и списывает препараты со склада"""
    task = Task.objects.select_for_update().get(pk=task_id)
    if task.status != Task.Status.PLANNED:
        raise ValueError(f"«{task.title}»: работа уже не в статусе «Запланировано»")
    for tp in task.taskpreparation_set.select_related("preparation"):
        StockMovement.objects.create(
            preparation=tp.preparation, type=StockMovement.Type.OUT,
            quantity=tp.amount, task=task, comment="Списание по выполненной работе")
    task.status = Task.Status.DONE
    task.done_at = timezone.now()
    task.save(update_fields=["status", "done_at"])
    return task