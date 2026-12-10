from django.contrib import admin
from django.urls import include, path
from monitoring.views import (
    landing,
    dashboard,
    login_page,
    register_page,
    monitor_detail,
    settings_page,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/monitors/", include("monitors.urls")),
    path("api/monitoring/", include("monitoring.urls")),
    path("", landing, name="landing"),
    path("login/", login_page, name="login-page"),
    path("register/", register_page, name="register-page"),
    path("dashboard/", dashboard, name="dashboard"),
    path(
        "dashboard/monitors/<int:monitor_id>/",
        monitor_detail,
        name="monitor-detail",
    ),
    path(
        "dashboard/settings/",
        settings_page,
        name="settings-page",
    ),
]
