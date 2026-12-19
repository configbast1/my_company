from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CompanyApi, ComplaintsApi, EmployeesApi, ProjectsApi, ServicesApi
from .viewsets import (ClientViewSet, ComplaintViewSet, CompanyView, DepartmentViewSet, EmployeeViewSet,
                       ProjectViewSet, ServiceViewSet)

# REST API v1 (Django REST Framework): /api/v1/<ресурс>/
router = DefaultRouter()
router.register("departments", DepartmentViewSet, basename="department")
router.register("employees", EmployeeViewSet, basename="employee")
router.register("services", ServiceViewSet, basename="service")
router.register("clients", ClientViewSet, basename="client")
router.register("projects", ProjectViewSet, basename="project")
router.register("complaints", ComplaintViewSet, basename="complaint")

app_name = "api"

urlpatterns = [
    # --- нова версія API на DRF ---
    path("v1/company/", CompanyView.as_view(), name="v1-company"),
    path("v1/", include(router.urls)),
    # --- перша версія (прості view для React-клієнта), лишається без змін ---
    path("company/", CompanyApi.as_view(), name="company"),
    path("services/", ServicesApi.as_view(), name="services"),
    path("employees/", EmployeesApi.as_view(), name="employees"),
    path("projects/", ProjectsApi.as_view(), name="projects"),
    path("complaints/", ComplaintsApi.as_view(), name="complaints"),
]
