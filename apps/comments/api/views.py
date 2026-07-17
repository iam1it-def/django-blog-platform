from collections import defaultdict

from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.blog.selectors import article_by_slug
from apps.comments import services
from apps.comments.models import Comment
from apps.core.api.permissions import IsOwnerOrReadOnly

from .serializers import CommentSerializer, CommentWriteSerializer


class CommentListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @extend_schema(responses=CommentSerializer(many=True))
    def get(self, request, slug):
        article = article_by_slug(slug, user=request.user)
        if article is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        # Single ordered query; MPTT guarantees parents precede their children.
        comments = list(
            Comment.objects.filter(article=article, is_active=True)
            .select_related("author")
        )
        children_map = defaultdict(list)
        roots = []
        for comment in comments:
            if comment.parent_id is None:
                roots.append(comment)
            else:
                children_map[comment.parent_id].append(comment)

        serializer = CommentSerializer(
            roots, many=True, context={"children_map": children_map, "request": request}
        )
        return Response(serializer.data)

    @extend_schema(request=CommentWriteSerializer, responses=CommentSerializer)
    def post(self, request, slug):
        article = article_by_slug(slug, user=request.user)
        if article is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        write = CommentWriteSerializer(data=request.data)
        write.is_valid(raise_exception=True)
        try:
            comment = services.create_comment(
                article=article,
                author=request.user,
                body=write.validated_data["body"],
                parent=write.validated_data.get("parent"),
            )
        except Exception as exc:  # domain ValidationError -> 400
            raise ValidationError(str(exc))

        return Response(
            CommentSerializer(comment, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class CommentDetailView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    serializer_class = CommentWriteSerializer
    queryset = Comment.objects.filter(is_active=True)

    def patch(self, request, pk):
        comment = get_object_or_404(self.get_queryset(), pk=pk)
        self.check_object_permissions(request, comment)
        write = CommentWriteSerializer(instance=comment, data=request.data, partial=True)
        write.is_valid(raise_exception=True)
        comment = services.update_comment(comment=comment, body=write.validated_data["body"])
        return Response(CommentSerializer(comment, context={"request": request}).data)

    def delete(self, request, pk):
        comment = get_object_or_404(self.get_queryset(), pk=pk)
        self.check_object_permissions(request, comment)
        services.soft_delete_comment(comment=comment)
        return Response(status=status.HTTP_204_NO_CONTENT)
