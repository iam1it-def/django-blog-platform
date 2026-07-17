"""Tag endpoints."""
from django.urls import path

from .views import TagDetailView, TagListView

app_name = "tags"

urlpatterns = [
    path("tags/", TagListView.as_view(), name="tag-list"),
    path("tags/<slug:slug>/", TagDetailView.as_view(), name="tag-detail"),
]
