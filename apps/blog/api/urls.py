"""Article, category, like and bookmark endpoints."""
from django.urls import path

from .views import (
    ArticleDetailView,
    ArticleLikeToggleView,
    ArticleListCreateView,
    BookmarkToggleView,
    CategoryListView,
    MyArticlesView,
    MyBookmarksView,
)

app_name = "blog"

urlpatterns = [
    path("articles/", ArticleListCreateView.as_view(), name="article-list"),
    path("articles/mine/", MyArticlesView.as_view(), name="article-mine"),
    path("articles/<slug:slug>/", ArticleDetailView.as_view(), name="article-detail"),
    path("articles/<slug:slug>/like/", ArticleLikeToggleView.as_view(), name="article-like"),
    path(
        "articles/<slug:slug>/bookmark/",
        BookmarkToggleView.as_view(),
        name="article-bookmark",
    ),
    path("bookmarks/", MyBookmarksView.as_view(), name="bookmark-list"),
    path("categories/", CategoryListView.as_view(), name="category-list"),
]
