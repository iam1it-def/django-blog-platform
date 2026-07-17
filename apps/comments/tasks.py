"""Notification tasks triggered by comment activity."""
from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from .models import Comment


@shared_task(ignore_result=True)
def notify_on_reply(comment_id: int):
    """Email the parent comment's author when someone replies to them."""
    comment = (
        Comment.objects.select_related("parent__author", "author", "article")
        .filter(pk=comment_id)
        .first()
    )
    if not comment or comment.parent is None:
        return

    parent_author = comment.parent.author
    # Don't notify people about replies to their own comments.
    if parent_author == comment.author:
        return

    send_mail(
        subject=f"New reply on “{comment.article.title}”",
        message=(
            f"{comment.author.username} replied to your comment:\n\n"
            f"{comment.body}"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[parent_author.email],
    )


@shared_task(ignore_result=True)
def notify_author_new_comment(comment_id: int):
    """Email the article's author about a new top-level comment."""
    comment = (
        Comment.objects.select_related("article__author", "author")
        .filter(pk=comment_id)
        .first()
    )
    if not comment:
        return

    author = comment.article.author
    if author == comment.author:
        return

    send_mail(
        subject=f"New comment on “{comment.article.title}”",
        message=f"{comment.author.username} commented on your article.",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[author.email],
    )
