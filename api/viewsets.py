"""DRF-контролери (ViewSet) для REST API «Моя компанія», версія v1.

Іменування ендпоінтів: /api/v1/<ресурс у множині, kebab-case>/[<id>/[<дія>/]]
    GET    /api/v1/services/            - колекція (пагінація ?page=, пошук ?search=, ?ordering=)
    POST   /api/v1/services/            - створити (staff)
    GET    /api/v1/services/5/          - один елемент
    PUT/PATCH/DELETE /api/v1/services/5/ - змінити / видалити (staff)
    GET    /api/v1/services/5/projects/ - вкладена колекція (проєкти, де є ця послуга)
"""
from django.db.models import Count
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.reverse import reverse
from rest_framework.views import APIView

from main.data import COMPANY, SECTIONS
from main.models import Client, Complaint, Department, Employee, Project, Service

from .permissions import ReadOnlyOrStaff
from .serializers import (ClientSerializer, ComplaintSerializer, DepartmentSerializer,
                          EmployeeSerializer, ProjectSerializer, ServiceSerializer)


class StandardPagination(PageNumberPagination):
    """25 елементів на сторінку; клієнт може попросити менше/більше через ?page_size= (до 100)."""
    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 100


def _bool_param(value):
    return {"true": True, "1": True, "false": False, "0": False}.get((value or "").lower())


class BaseViewSet(viewsets.ModelViewSet):
    permission_classes = [ReadOnlyOrStaff]
    pagination_class = StandardPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]

    def paginated(self, queryset, serializer_class):
        """Допоміжний метод для вкладених колекцій (@action)."""
        page = self.paginate_queryset(queryset)
        serializer = serializer_class(page, many=True, context={"request": self.request})
        return self.get_paginated_response(serializer.data)


class DepartmentViewSet(BaseViewSet):
    """Відділи: /api/v1/departments/"""
    serializer_class = DepartmentSerializer
    search_fields = ["name", "description"]
    ordering_fields = ["name", "floor", "created_at"]

    def get_queryset(self):
        return Department.objects.annotate(employees_count=Count("employees")).order_by("name", "pk")

    @action(detail=True, methods=["get"])
    def employees(self, request, pk=None):
        """Співробітники відділу: /api/v1/departments/<id>/employees/"""
        department = self.get_object()
        return self.paginated(department.employees.order_by("full_name", "pk"), EmployeeSerializer)


class EmployeeViewSet(BaseViewSet):
    """Співробітники: /api/v1/employees/?department=<id>&search=<текст>"""
    serializer_class = EmployeeSerializer
    search_fields = ["full_name", "position", "email"]
    ordering_fields = ["full_name", "hire_date", "position"]

    def get_queryset(self):
        qs = Employee.objects.select_related("department").order_by("full_name", "pk")
        department = self.request.query_params.get("department")
        if department and department.isdigit():
            qs = qs.filter(department_id=int(department))
        return qs


class ServiceViewSet(BaseViewSet):
    """Послуги: /api/v1/services/?is_active=true&search=<текст>&ordering=-price_from"""
    serializer_class = ServiceSerializer
    search_fields = ["title", "description"]
    ordering_fields = ["title", "price_from"]

    def get_queryset(self):
        qs = Service.objects.order_by("title", "pk")
        active = _bool_param(self.request.query_params.get("is_active"))
        if active is not None:
            qs = qs.filter(is_active=active)
        return qs

    @action(detail=True, methods=["get"])
    def projects(self, request, pk=None):
        """Проєкти, у яких використана послуга: /api/v1/services/<id>/projects/"""
        service = self.get_object()
        qs = service.projects.select_related("client").prefetch_related("services").order_by("-start_date", "pk")
        return self.paginated(qs, ProjectSerializer)


class ClientViewSet(BaseViewSet):
    """Клієнти: /api/v1/clients/"""
    serializer_class = ClientSerializer
    search_fields = ["company_name", "contact_person", "email", "country"]
    ordering_fields = ["company_name", "country"]

    def get_queryset(self):
        return Client.objects.annotate(projects_count=Count("projects")).order_by("company_name", "pk")

    @action(detail=True, methods=["get"])
    def projects(self, request, pk=None):
        """Проєкти клієнта: /api/v1/clients/<id>/projects/"""
        client = self.get_object()
        qs = client.projects.select_related("client").prefetch_related("services").order_by("-start_date", "pk")
        return self.paginated(qs, ProjectSerializer)


class ProjectViewSet(BaseViewSet):
    """Проєкти: /api/v1/projects/?status=in_progress&client=<id>"""
    serializer_class = ProjectSerializer
    search_fields = ["name", "client__company_name"]
    ordering_fields = ["start_date", "name", "status"]

    def get_queryset(self):
        qs = Project.objects.select_related("client").prefetch_related("services").order_by("-start_date", "pk")
        params = self.request.query_params
        if params.get("status"):
            qs = qs.filter(status=params["status"])
        if params.get("client", "").isdigit():
            qs = qs.filter(client_id=int(params["client"]))
        return qs


class ComplaintViewSet(BaseViewSet):
    """Скарги: /api/v1/complaints/. POST може будь-хто, перегляд і зміна - лише staff."""
    serializer_class = ComplaintSerializer
    search_fields = ["full_name", "subject", "email"]
    ordering_fields = ["created_at", "status"]

    def get_queryset(self):
        qs = Complaint.objects.select_related("service").order_by("-created_at", "-pk")
        if self.request.query_params.get("status"):
            qs = qs.filter(status=self.request.query_params["status"])
        return qs

    def get_permissions(self):
        return [AllowAny()] if self.action == "create" else [IsAdminUser()]


class CompanyView(APIView):
    """Інформація про компанію + розділи: /api/v1/company/"""

    def get(self, request):
        sections = [
            {"slug": slug, "title": s["title"], "icon": s["icon"], "description": s["description"]}
            for slug, s in SECTIONS.items()
        ]
        return Response({**COMPANY, "sections": sections})