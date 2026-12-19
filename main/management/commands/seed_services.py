"""Заповнює БД тестовими послугами, щоб було що показувати в пагінаторі.

    python manage.py seed_services          # довести кількість послуг до 112
    python manage.py seed_services --total 60
"""
from decimal import Decimal

from django.core.management.base import BaseCommand

from main.models import Service

AREAS = [
    "Веб-розробка", "Мобільний застосунок", "Інтернет-магазин", "CRM-система", "Чат-бот",
    "UI/UX дизайн", "Брендинг", "SEO-оптимізація", "Хмарна міграція", "DevOps-супровід",
    "Тестування ПЗ", "Аналітика даних", "Інтеграція API", "Кібербезпека", "Технічна підтримка",
]
KINDS = [
    "Старт", "Стандарт", "Преміум", "Аудит", "Консультація", "Супровід", "Експрес", "Під ключ",
]


class Command(BaseCommand):
    help = "Додає тестові послуги, доки їх загальна кількість не дорівнюватиме --total (за замовчуванням 112)"

    def add_arguments(self, parser):
        parser.add_argument("--total", type=int, default=112, help="Скільки послуг має бути в БД")

    def handle(self, *args, **options):
        total = options["total"]
        missing = total - Service.objects.count()
        if missing <= 0:
            self.stdout.write(f"Вже є {Service.objects.count()} послуг, нічого додавати.")
            return

        created = 0
        for index in range(len(AREAS) * len(KINDS)):
            if created >= missing:
                break
            area = AREAS[index % len(AREAS)]
            kind = KINDS[index // len(AREAS)]
            title = f"{area}: {kind}"
            _, was_created = Service.objects.get_or_create(
                title=title,
                defaults={
                    "description": f"{kind}: {area.lower()} для вашого бізнесу.",
                    "price_from": Decimal(3000 + (index * 750) % 47000),
                    "is_active": index % 7 != 0,
                },
            )
            created += was_created
        self.stdout.write(self.style.SUCCESS(f"Додано {created}. Тепер у БД {Service.objects.count()} послуг."))