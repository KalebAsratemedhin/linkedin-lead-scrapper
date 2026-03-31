from django.urls import include, path

urlpatterns = [
    path("", include("apps.linkedin.api.urls")),
    path("", include("apps.leads.api.urls")),
]

