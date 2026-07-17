from rest_framework import serializers

from apps.blog.models import Article, ArticleStatus, Category
from apps.tags.api.serializers import TagSerializer


class AuthorSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    username = serializers.CharField(read_only=True)


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug", "description", "parent")


class ArticleListSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    likes_total = serializers.IntegerField(read_only=True, default=0)
    comments_total = serializers.IntegerField(read_only=True, default=0)
    liked = serializers.BooleanField(read_only=True, default=False)
    bookmarked = serializers.BooleanField(read_only=True, default=False)

    class Meta:
        model = Article
        fields = (
            "id", "title", "slug", "excerpt", "cover_image",
            "author", "category", "tags", "status", "published_at",
            "views_count", "likes_total", "comments_total",
            "liked", "bookmarked",
        )


class ArticleDetailSerializer(ArticleListSerializer):
    class Meta(ArticleListSerializer.Meta):
        fields = ArticleListSerializer.Meta.fields + (
            "body_html", "meta_title", "meta_description", "created_at", "updated_at",
        )


class ArticleWriteSerializer(serializers.ModelSerializer):
    tags = serializers.ListField(
        child=serializers.CharField(max_length=50),
        required=False,
        allow_empty=True,
        help_text="List of tag names; unknown tags are created automatically.",
    )

    class Meta:
        model = Article
        fields = (
            "title", "excerpt", "body_markdown", "cover_image",
            "category", "tags", "status", "meta_title", "meta_description",
        )

    def validate_status(self, value):
        if value not in ArticleStatus.values:
            raise serializers.ValidationError("Invalid status.")
        return value
