"""Comment endpoints (nested threads)."""
from django.urls import path

from .views import CommentDetailView, CommentListCreateView

app_name = "comments"

urlpatterns = [
    path(
        "articles/<slug:slug>/comments/",
        CommentListCreateView.as_view(),
        name="comment-list",
    ),
    path("comments/<int:pk>/", CommentDetailView.as_view(), name="comment-detail"),
]
