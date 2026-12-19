"""Серіалізатори DRF: перетворюють моделі на JSON і назад (з валідацією)."""
from rest_framework import serializers

from main.models import Client, Complaint, Department, Employee, Project, Service


class DepartmentSerializer(serializers.ModelSerializer):
    employees_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Department
        fields = ["id", "name", "description", "floor", "created_at", "employees_count"]


class EmployeeSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)

    class Meta:
        model = Employee
        fields = ["id", "full_name", "position", "email", "hire_date", "department", "department_name"]


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ["id", "title", "description", "price_from", "is_active", "image"]


class ClientSerializer(serializers.ModelSerializer):
    projects_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Client
        fields = ["id", "company_name", "contact_person", "phone", "email", "country", "projects_count"]


class ProjectSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source="client.company_name", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    service_titles = serializers.SlugRelatedField(
        source="services", many=True, read_only=True, slug_field="title")

    class Meta:
        model = Project
        fields = ["id", "name", "status", "status_display", "start_date",
                  "client", "client_name", "services", "service_titles"]


class ComplaintSerializer(serializers.ModelSerializer):
    """Скарга: ті самі правила, що й у веб-формі ComplaintForm."""
    agree = serializers.BooleanField(write_only=True)
    service = serializers.PrimaryKeyRelatedField(
        queryset=Service.objects.filter(is_active=True), required=False, allow_null=True)

    class Meta:
        model = Complaint
        fields = [
            "id", "full_name", "email", "phone", "complaint_type", "service", "product_name",
            "order_number", "purchase_date", "subject", "description", "resolution",
            "wants_callback", "agree", "status", "created_at",
        ]
        read_only_fields = ["id", "status", "created_at"]

    def validate_agree(self, value):
        if not value:
            raise serializers.ValidationError("Без згоди ми не можемо прийняти скаргу.")
        return value

    def validate_description(self, value):
        value = value.strip()
        if len(value) < 20:
            raise serializers.ValidationError("Опишіть проблему детальніше (мінімум 20 символів).")
        return value

    def validate(self, attrs):
        kind = attrs.get("complaint_type", "service")
        errors = {}
        if kind == "service" and not attrs.get("service"):
            errors["service"] = "Оберіть послугу, на яку скаржитесь."
        if kind == "product" and not attrs.get("product_name"):
            errors["product_name"] = "Вкажіть назву товару."
        if attrs.get("wants_callback") and not attrs.get("phone"):
            errors["phone"] = "Вкажіть телефон, щоб ми могли передзвонити."
        if errors:
            raise serializers.ValidationError(errors)
        return attrs

    def create(self, validated_data):
        validated_data.pop("agree", None)
        return super().create(validated_data)