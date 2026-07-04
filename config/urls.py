"""URLs globales del proyecto."""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    # Admin de Django
    path("admin/", admin.site.urls),

    # Endpoints de las apps
    path("api/cultivo/", include("apps.cultivo.urls")),
    path("api/calendario/", include("apps.calendario.urls")),
    path("api/tareas/", include("apps.tareas.urls")),

    # JWT estándar (login por usuario/contraseña si se necesita)
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # Página de inicio
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    
    # Frontend App
    path("app/cultivo/", TemplateView.as_view(template_name="app/cultivo.html"), name="app_cultivo"),
    path("app/calendario/", TemplateView.as_view(template_name="app/calendario.html"), name="app_calendario"),
    path("app/tareas/", TemplateView.as_view(template_name="app/tareas.html"), name="app_tareas"),
    path("app/inventario/", TemplateView.as_view(template_name="app/inventario.html"), name="app_inventario"),
]
