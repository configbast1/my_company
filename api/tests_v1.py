import json

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from main.models import Client, Complaint, Department, Employee, Project, Service


class ApiV1Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dep = Department.objects.create(name="ТестВідділ", floor=1)
        cls.emp = Employee.objects.create(full_name="Тестовий Тест", position="QA", email="t@test.ua",
                                          hire_date="2024-01-01", department=cls.dep)
        cls.srv = Service.objects.create(title="ТестПослуга", description="опис", price_from=1500)
        cls.off = Service.objects.create(title="Вимкнена", description="x", price_from=1, is_active=False)
        cls.cli = Client.objects.create(company_name="ТестКлієнт", contact_person="І", phone="1", email="c@test.ua")
        cls.prj = Project.objects.create(name="ТестПроєкт", client=cls.cli, status="in_progress",
                                         start_date="2026-01-01")
        cls.prj.services.add(cls.srv)
        cls.staff = get_user_model().objects.create_user("boss", password="x", is_staff=True)

    def test_api_root_and_collections_are_json(self):
        root = self.client.get("/api/v1/", HTTP_ACCEPT="application/json")
        self.assertEqual(root.status_code, 200)
        for name in ("departments", "employees", "services", "clients", "projects", "complaints"):
            self.assertIn(name, root.json())
        for name in ("departments", "employees", "services", "clients", "projects"):
            response = self.client.get(f"/api/v1/{name}/", HTTP_ACCEPT="application/json")
            self.assertEqual(response.status_code, 200, name)
            self.assertEqual(response["Content-Type"], "application/json", name)
            self.assertIn("results", response.json(), name)

    def test_pagination_shape_and_page_size(self):
        data = self.client.get("/api/v1/services/", {"page_size": 1}).json()
        self.assertEqual(data["count"], Service.objects.count())
        self.assertEqual(len(data["results"]), 1)
        self.assertIsNotNone(data["next"])

    def test_detail_and_nested_fields(self):
        data = self.client.get(f"/api/v1/projects/{self.prj.pk}/").json()
        self.assertEqual(data["client_name"], "ТестКлієнт")
        self.assertEqual(data["service_titles"], ["ТестПослуга"])
        self.assertEqual(data["status_display"], "У роботі")
        self.assertEqual(self.client.get("/api/v1/projects/999999/").status_code, 404)

    def test_price_is_number(self):
        item = self.client.get(f"/api/v1/services/{self.srv.pk}/").json()
        self.assertIsInstance(item["price_from"], (int, float))

    def test_filters_search_ordering(self):
        items = self.client.get("/api/v1/services/", {"is_active": "false"}).json()["results"]
        self.assertIn("Вимкнена", [s["title"] for s in items])
        self.assertTrue(all(s["is_active"] is False for s in items))
        found = self.client.get("/api/v1/services/", {"search": "ТестПосл"}).json()["results"]
        self.assertEqual([s["id"] for s in found], [self.srv.pk])
        ordered = self.client.get("/api/v1/services/", {"ordering": "-price_from"}).json()["results"]
        prices = [s["price_from"] for s in ordered]
        self.assertEqual(prices, sorted(prices, reverse=True))
        emps = self.client.get("/api/v1/employees/", {"department": self.dep.pk}).json()["results"]
        self.assertEqual([e["id"] for e in emps], [self.emp.pk])
        prjs = self.client.get("/api/v1/projects/", {"status": "planned"}).json()["results"]
        self.assertTrue(all(p["status"] == "planned" for p in prjs))
        self.assertNotIn(self.prj.pk, [p["id"] for p in prjs])

    def test_nested_collections(self):
        d = self.client.get(f"/api/v1/departments/{self.dep.pk}/employees/").json()
        self.assertEqual(d["count"], 1)
        s = self.client.get(f"/api/v1/services/{self.srv.pk}/projects/").json()
        self.assertEqual(s["results"][0]["name"], "ТестПроєкт")
        c = self.client.get(f"/api/v1/clients/{self.cli.pk}/projects/").json()
        self.assertEqual(c["count"], 1)

    def test_company_endpoint(self):
        data = self.client.get("/api/v1/company/").json()
        self.assertEqual(data["name"], "ТехноСвіт")
        self.assertEqual(len(data["sections"]), 5)

    def test_anonymous_cannot_write_but_staff_can(self):
        payload = {"title": "Нова", "description": "d", "price_from": 10}
        self.assertEqual(self.client.post("/api/v1/services/", payload).status_code, 403)
        self.client.force_login(self.staff)
        created = self.client.post("/api/v1/services/", payload)
        self.assertEqual(created.status_code, 201)
        pk = created.json()["id"]
        self.assertEqual(self.client.patch(f"/api/v1/services/{pk}/", json.dumps({"price_from": 20}),
                                           content_type="application/json").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/v1/services/{pk}/").status_code, 204)

    def test_complaint_create_open_list_staff_only(self):
        payload = {
            "full_name": "Іван", "email": "i@test.ua", "complaint_type": "service", "service": self.srv.pk,
            "subject": "Тема", "description": "Достатньо довгий опис проблеми для перевірки.", "agree": True,
        }
        response = self.client.post("/api/v1/complaints/", json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(response.json()["status"], "new")
        self.assertNotIn("agree", response.json())
        self.assertEqual(Complaint.objects.count(), 1)
        self.assertEqual(self.client.get("/api/v1/complaints/").status_code, 403)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get("/api/v1/complaints/").json()["count"], 1)

    def test_complaint_validation_errors(self):
        payload = {"full_name": "І", "email": "bad", "complaint_type": "service",
                   "subject": "Т", "description": "коротко", "agree": False}
        response = self.client.post("/api/v1/complaints/", json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 400)
        errors = response.json()
        for field in ("email", "description", "agree"):
            self.assertIn(field, errors)
        self.assertEqual(Complaint.objects.count(), 0)

    def test_browsable_api_html(self):
        response = self.client.get("/api/v1/services/", HTTP_ACCEPT="text/html")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response["Content-Type"])

    def test_legacy_endpoints_still_work(self):
        self.assertEqual(self.client.get(reverse("api:services")).status_code, 200)