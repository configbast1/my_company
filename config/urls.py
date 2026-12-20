from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

from main.panel import AdminPanelView
from main.views import ComplaintView, ServiceListView

urlpatterns = [
    path("admin/", admin.site.urls),
    # JSON API для окремого React-клієнта
    path("api/", include("api.urls")),
    # вхід/вихід для Browsable API (кнопка Log in на сторінках /api/v1/...)
    path("api-auth/", include("rest_framework.urls")),
    # власна адмінка «Моя компанія» (стоїть до шаблону /<розділ>/)
    path("panel/", AdminPanelView.as_view(), name="panel"),
    # форма «Скарга на товар або послугу»
    path("complaint/", ComplaintView.as_view(), name="complaint"),
    # каталог послуг з пагінацією: /catalog/?page=2
    path("catalog/", ServiceListView.as_view(), name="catalog"),
    # реєстрація, вхід, вихід: /register/, /login/, /logout/
    path("", include("accounts.urls")),
    # підрозділи (окремий додаток): /<розділ>/<підрозділ>/
    path("", include("subsections.urls")),
    # головна та 5 розділів: /, /<розділ>/
    path("", include("main.urls")),
]

# фото послуг з /media/ (на хостингу теж, бо DEBUG вимкнено)
urlpatterns += [
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
