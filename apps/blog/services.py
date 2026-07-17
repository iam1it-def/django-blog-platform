"""Write-side operations for the blog domain."""
from django.db import transaction
from django.db.models import F

from apps.tags.models import Tag

from .models import Article, ArticleLike, Bookmark


def _resolve_tags(tag_names):
    """Map a list of tag names to Tag rows, creating any that are new."""
    tags = []
    for name in tag_names:
        name = name.strip()
        if not name:
            continue
        tag, _ = Tag.objects.get_or_create(name=name)
        tags.append(tag)
    return tags


@transaction.atomic
def create_article(*, author, tags=None, **fields) -> Article:
    article = Article(author=author, **fields)
    article.save()
    if tags:
        article.tags.set(_resolve_tags(tags))
    return article


@transaction.atomic
def update_article(*, article: Article, tags=None, **fields) -> Article:
    for name, value in fields.items():
        setattr(article, name, value)
    article.save()
    if tags is not None:
        article.tags.set(_resolve_tags(tags))
    return article


def register_view(article: Article) -> None:
    """Increment the view counter without a read-modify-write race."""
    Article.objects.filter(pk=article.pk).update(views_count=F("views_count") + 1)


def toggle_like(*, article: Article, user) -> bool:
    """Return True if the article is liked after the call, False otherwise."""
    like = ArticleLike.objects.filter(article=article, user=user).first()
    if like is not None:
        like.delete()
        return False
    ArticleLike.objects.create(article=article, user=user)
    return True


def toggle_bookmark(*, article: Article, user) -> bool:
    bookmark = Bookmark.objects.filter(article=article, user=user).first()
    if bookmark is not None:
        bookmark.delete()
        return False
    Bookmark.objects.create(article=article, user=user)
    return True
