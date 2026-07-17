from django.conf import settings
from django.db import models
from mptt.models import MPTTModel, TreeForeignKey

from apps.blog.models import Article
from apps.core.models import TimeStampedModel


class Comment(MPTTModel, TimeStampedModel):
    """Threaded comment.

    Nesting is handled by django-mptt, which keeps a materialised tree in the
    database so an entire thread can be fetched in a single ordered query.
    """

    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    parent = TreeForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
    )
    body = models.TextField(max_length=5000)
    is_active = models.BooleanField(default=True)
    edited = models.BooleanField(default=False)

    class MPTTMeta:
        order_insertion_by = ["created_at"]

    class Meta:
        # MPTT already indexes the tree columns (tree_id, lft, rght); this
        # covers the common "active comments for an article" lookup.
        indexes = [
            models.Index(fields=["article", "is_active"]),
        ]

    def __str__(self):
        return f"Comment<{self.author_id} on {self.article_id}>"
