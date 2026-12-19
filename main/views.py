from django.contrib import messages
from django.http import Http404
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, TemplateView

from accounts.mixins import SiteLoginRequiredMixin
from subsections.data import SUBSECTIONS

from .data import SECTIONS
from .forms import ComplaintForm
from .models import Service

# скільки послуг показуємо на одній сторінці (за завданням - не більше 24-25)
SERVICES_PER_PAGE = 25


class HomeView(SiteLoginRequiredMixin, TemplateView):
    """Головна сторінка: перелік усіх 5 розділів. Доступна лише після входу."""
    template_name = "main/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["sections"] = SECTIONS
        return context


class SectionView(TemplateView):
    """Сторінка розділу: опис + картки його підрозділів."""
    template_name = "main/section.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        slug = kwargs["section"]
        if slug not in SECTIONS:
            raise Http404("Розділ не знайдено")
        context["section_slug"] = slug
        context["section"] = SECTIONS[slug]
        context["subsections"] = SUBSECTIONS.get(slug, {})
        return context


class ComplaintView(CreateView):
    """Форма «Скарга на товар або послугу»: зберігає скаргу в БД."""
    form_class = ComplaintForm
    template_name = "main/complaint.html"
    success_url = reverse_lazy("complaint")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            f"Дякуємо! Скаргу №{self.object.pk} прийнято. Ми відповімо на {self.object.email} протягом 2 робочих днів.",
        )
        return response


class ServiceListView(ListView):
    """Каталог послуг з посторінковим виведенням (по 25 на сторінку).

    Для 112 послуг виходить 5 сторінок: 25 + 25 + 25 + 25 + 12.
    """
    model = Service
    template_name = "main/service_list.html"
    context_object_name = "services"
    paginate_by = SERVICES_PER_PAGE

    def get_queryset(self):
        # pk у сортуванні - щоб порядок був стабільним і записи не "стрибали" між сторінками
        return Service.objects.order_by("title", "pk")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        page = context["page_obj"]
        paginator = context["paginator"]
        context["section_slug"] = "services"
        context["total"] = paginator.count
        context["page_range"] = paginator.get_elided_page_range(page.number, on_each_side=2, on_ends=1)
        return context