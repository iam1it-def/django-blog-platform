from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import generics, permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.blog import selectors, services
from apps.blog.models import Article, Category
from apps.core.api.permissions import IsAuthorOrReadOnly, IsOwnerOrReadOnly

from .filters import ArticleFilter
from .serializers import (
    ArticleDetailSerializer,
    ArticleListSerializer,
    ArticleWriteSerializer,
    CategorySerializer,
)


class ArticleListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthorOrReadOnly]
    filterset_class = ArticleFilter
    search_fields = ("title", "excerpt", "body_markdown")
    ordering_fields = ("published_at", "views_count", "created_at")
    ordering = ("-published_at",)

    def get_queryset(self):
        return selectors.published_articles(user=self.request.user)

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ArticleWriteSerializer
        return ArticleListSerializer

    def create(self, request, *args, **kwargs):
        write = ArticleWriteSerializer(data=request.data)
        write.is_valid(raise_exception=True)
        article = services.create_article(author=request.user, **write.validated_data)
        read = ArticleDetailSerializer(article, context=self.get_serializer_context())
        return Response(read.data, status=status.HTTP_201_CREATED)


class ArticleDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthorOrReadOnly, IsOwnerOrReadOnly]
    lookup_field = "slug"

    def get_queryset(self):
        # Owners can retrieve their own drafts; everyone else sees published.
        user = self.request.user
        if user.is_authenticated and self.request.method not in permissions.SAFE_METHODS:
            return selectors.articles_for_editing(user)
        return selectors.published_articles(user=user)

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return ArticleWriteSerializer
        return ArticleDetailSerializer

    def retrieve(self, request, *args, **kwargs):
        article = self.get_object()
        services.register_view(article)
        # Reflect the increment we just persisted in the response body.
        article.views_count += 1
        serializer = ArticleDetailSerializer(article, context=self.get_serializer_context())
        return Response(serializer.data)

    def update(self, request, *args, **kwargs):
        article = self.get_object()
        write = ArticleWriteSerializer(
            instance=article, data=request.data, partial=kwargs.get("partial", False)
        )
        write.is_valid(raise_exception=True)
        article = services.update_article(article=article, **write.validated_data)
        read = ArticleDetailSerializer(article, context=self.get_serializer_context())
        return Response(read.data)


@extend_schema(
    request=None,
    responses=inline_serializer("LikeToggle", {"liked": serializers.BooleanField()}),
)
class ArticleLikeToggleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, slug):
        article = selectors.article_by_slug(slug, user=request.user)
        if article is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        liked = services.toggle_like(article=article, user=request.user)
        return Response({"liked": liked})


@extend_schema(
    request=None,
    responses=inline_serializer("BookmarkToggle", {"bookmarked": serializers.BooleanField()}),
)
class BookmarkToggleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, slug):
        article = selectors.article_by_slug(slug, user=request.user)
        if article is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        bookmarked = services.toggle_bookmark(article=article, user=request.user)
        return Response({"bookmarked": bookmarked})


class MyBookmarksView(generics.ListAPIView):
    serializer_class = ArticleListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Article.objects.none()
        return selectors.user_bookmarks(self.request.user)


class MyArticlesView(generics.ListAPIView):
    serializer_class = ArticleListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Article.objects.none()
        return selectors.articles_for_editing(self.request.user)


class CategoryListView(generics.ListAPIView):
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    queryset = Category.objects.all()
