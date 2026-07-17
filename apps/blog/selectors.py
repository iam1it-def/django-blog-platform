"""Read-side query helpers for the blog domain."""
from django.db.models import Count, Exists, OuterRef

from .models import Article, ArticleLike, Bookmark


def _annotate_engagement(queryset, user):
    """Attach like/bookmark counts and, for authenticated users, whether the
    current user has liked/bookmarked each article."""
    queryset = queryset.annotate(
        likes_total=Count("likes", distinct=True),
        comments_total=Count("comments", distinct=True),
    )
    if user and user.is_authenticated:
        queryset = queryset.annotate(
            liked=Exists(
                ArticleLike.objects.filter(article=OuterRef("pk"), user=user)
            ),
            bookmarked=Exists(
                Bookmark.objects.filter(article=OuterRef("pk"), user=user)
            ),
        )
    return queryset


def published_articles(user=None):
    queryset = (
        Article.published.select_related("author", "category")
        .prefetch_related("tags")
    )
    return _annotate_engagement(queryset, user)


def article_by_slug(slug, user=None):
    return published_articles(user=user).filter(slug=slug).first()


def articles_for_editing(user):
    """Drafts and published pieces the given author owns."""
    queryset = (
        Article.objects.filter(author=user)
        .select_related("author", "category")
        .prefetch_related("tags")
    )
    return _annotate_engagement(queryset, user)


def user_bookmarks(user):
    return published_articles(user=user).filter(bookmarks__user=user)
