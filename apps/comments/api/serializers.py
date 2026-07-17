from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.comments.models import Comment


class CommentAuthorSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    username = serializers.CharField(read_only=True)


class CommentSerializer(serializers.ModelSerializer):
    """Serialises a comment and its replies.

    Children are read from a ``children_map`` provided in the serializer
    context, so an entire thread renders from a single database query instead
    of walking the tree node by node.
    """

    author = CommentAuthorSerializer(read_only=True)
    children = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ("id", "author", "body", "parent", "edited", "is_active", "created_at", "children")
        read_only_fields = ("id", "author", "parent", "edited", "is_active", "created_at")

    @extend_schema_field({"type": "array", "items": {"type": "object"}})
    def get_children(self, obj):
        children_map = self.context.get("children_map", {})
        children = children_map.get(obj.id, [])
        return CommentSerializer(children, many=True, context=self.context).data


class CommentWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("body", "parent")
