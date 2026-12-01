from django.core.management.base import BaseCommand

from apps.notifications import tasks


class Command(BaseCommand):
    help = "Запустить напоминание вручную: upcoming | overdue | shortage | expiring"

    def add_arguments(self, parser):
        parser.add_argument("kind", choices=["upcoming", "overdue", "shortage", "expiring"])

    def handle(self, *args, **options):
        func = {"upcoming": tasks.remind_upcoming, "overdue": tasks.remind_overdue,
                "shortage": tasks.check_shortage, "expiring": tasks.check_expiring}[options["kind"]]
        self.stdout.write(f"Отправлено позиций: {func()}")