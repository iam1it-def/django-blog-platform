from django.db.models import Count, Q
from rest_framework import generics, permissions

from apps.blog.models import ArticleStatus
from apps.tags.models import Tag

from .serializers import TagSerializer


class TagListView(generics.ListAPIView):
    serializer_class = TagSerializer
    permission_classes = [permissions.AllowAny]
    search_fields = ("name",)

    def get_queryset(self):
        # Expose how many published articles carry each tag.
        return Tag.objects.annotate(
            article_count=Count(
                "articles",
                filter=Q(articles__status=ArticleStatus.PUBLISHED),
            )
        ).order_by("name")


class TagDetailView(generics.RetrieveAPIView):
    serializer_class = TagSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        return Tag.objects.annotate(
            article_count=Count(
                "articles",
                filter=Q(articles__status=ArticleStatus.PUBLISHED),
            )
        )
