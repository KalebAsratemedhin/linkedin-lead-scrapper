from django.urls import path

from apps.linkedin.api import views

urlpatterns = [
    path("linkedin/sync/posts/", views.sync_from_posts),
    path("linkedin/sync/profile/", views.sync_from_profile),
]

