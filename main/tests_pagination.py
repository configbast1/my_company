from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Service


class ServicePaginationTests(TestCase):
    """112 послуг -> 5 сторінок: 25 + 25 + 25 + 25 + 12."""

    @classmethod
    def setUpTestData(cls):
        Service.objects.all().delete()
        Service.objects.bulk_create(
            Service(title=f"Послуга {i:03d}", description="тест", price_from=1000 + i) for i in range(112)
        )

    def get_page(self, number):
        return self.client.get(reverse("catalog"), {"page": number})

    def test_five_pages_with_expected_sizes(self):
        sizes = [len(self.get_page(n).context["services"]) for n in range(1, 6)]
        self.assertEqual(sizes, [25, 25, 25, 25, 12])

    def test_paginator_totals(self):
        response = self.get_page(1)
        self.assertEqual(response.context["paginator"].num_pages, 5)
        self.assertEqual(response.context["paginator"].count, 112)

    def test_default_is_first_page(self):
        response = self.client.get(reverse("catalog"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page_obj"].number, 1)

    def test_pages_do_not_overlap_and_cover_all(self):
        seen = []
        for n in range(1, 6):
            seen += [s.pk for s in self.get_page(n).context["services"]]
        self.assertEqual(len(seen), 112)
        self.assertEqual(len(set(seen)), 112)

    def test_page_after_last_is_404(self):
        self.assertEqual(self.get_page(6).status_code, 404)

    def test_bad_page_is_404(self):
        self.assertEqual(self.get_page("abc").status_code, 404)

    def test_pager_links_rendered(self):
        html = self.get_page(2).content.decode()
        self.assertIn('href="?page=1"', html)
        self.assertIn('href="?page=3"', html)
        self.assertIn("Сторінка <b>2</b> з <b>5</b>", html)

    def test_no_pager_for_few_services(self):
        Service.objects.filter(pk__gt=Service.objects.order_by("pk").first().pk + 9).delete()
        response = self.get_page(1)
        self.assertNotContains(response, "pager__item")


class SeedServicesCommandTests(TestCase):
    def test_command_makes_112_and_is_idempotent(self):
        call_command("seed_services", verbosity=0)
        self.assertEqual(Service.objects.count(), 112)
        call_command("seed_services", verbosity=0)
        self.assertEqual(Service.objects.count(), 112)