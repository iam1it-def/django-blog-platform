"""Write-side operations for the comments domain."""
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Comment
from .tasks import notify_author_new_comment, notify_on_reply


@transaction.atomic
def create_comment(*, article, author, body: str, parent: Comment | None = None) -> Comment:
    if parent is not None and parent.article_id != article.id:
        raise ValidationError("The parent comment belongs to a different article.")

    comment = Comment.objects.create(
        article=article,
        author=author,
        body=body,
        parent=parent,
    )

    # Fan out notifications off the request path.
    if parent is not None:
        notify_on_reply.delay(comment.pk)
    else:
        notify_author_new_comment.delay(comment.pk)
    return comment


def update_comment(*, comment: Comment, body: str) -> Comment:
    comment.body = body
    comment.edited = True
    comment.save(update_fields=["body", "edited", "updated_at"])
    return comment


def soft_delete_comment(*, comment: Comment) -> None:
    """Hide a comment while preserving thread structure for its replies."""
    comment.is_active = False
    comment.body = ""
    comment.save(update_fields=["is_active", "body", "updated_at"])
