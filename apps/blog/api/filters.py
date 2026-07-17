from django_filters import rest_framework as filters

from apps.blog.models import Article


class ArticleFilter(filters.FilterSet):
    category = filters.CharFilter(field_name="category__slug", lookup_expr="iexact")
    tag = filters.CharFilter(field_name="tags__slug", lookup_expr="iexact")
    author = filters.CharFilter(field_name="author__username", lookup_expr="iexact")
    published_after = filters.IsoDateTimeFilter(field_name="published_at", lookup_expr="gte")
    published_before = filters.IsoDateTimeFilter(field_name="published_at", lookup_expr="lte")

    class Meta:
        model = Article
        fields = ("category", "tag", "author")
