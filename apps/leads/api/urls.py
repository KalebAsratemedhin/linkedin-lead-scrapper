from django.urls import path

from apps.leads.api.views import export_leads_csv

urlpatterns = [
    path("leads/export.csv", export_leads_csv, name="leads-export-csv"),
]

