from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.core.models import SEOModel, TimeStampedModel, unique_slugify
from apps.tags.models import Tag

from .markdown import render_markdown


class Category(TimeStampedModel, SEOModel):
    """Hierarchical grouping for articles (supports one level of nesting)."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children",
    )

    class Meta:
        verbose_name_plural = "categories"
        ordering = ("name",)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slugify(self, self.name)
        super().save(*args, **kwargs)


class ArticleStatus(models.TextChoices):
    DRAFT = "draft", _("Draft")
    PUBLISHED = "published", _("Published")


class PublishedArticleManager(models.Manager):
    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(status=ArticleStatus.PUBLISHED, published_at__lte=timezone.now())
        )


class Article(TimeStampedModel, SEOModel):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="articles",
    )
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    excerpt = models.CharField(max_length=300, blank=True)

    # Body is authored in Markdown; the HTML is rendered and cached on save.
    body_markdown = models.TextField()
    body_html = models.TextField(editable=False, blank=True)

    cover_image = models.ImageField(upload_to="articles/covers/", blank=True, null=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="articles",
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name="articles")

    status = models.CharField(
        max_length=16,
        choices=ArticleStatus.choices,
        default=ArticleStatus.DRAFT,
        db_index=True,
    )
    published_at = models.DateTimeField(null=True, blank=True, db_index=True)
    views_count = models.PositiveIntegerField(default=0, editable=False)

    objects = models.Manager()
    published = PublishedArticleManager()

    class Meta:
        ordering = ("-published_at", "-created_at")
        indexes = [
            models.Index(fields=["status", "published_at"]),
            models.Index(fields=["slug"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slugify(self, self.title, max_length=220)
        self.body_html = render_markdown(self.body_markdown)
        if not self.excerpt:
            self.excerpt = self._build_excerpt()
        # Stamp the publish time the first time an article goes public.
        if self.status == ArticleStatus.PUBLISHED and self.published_at is None:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def _build_excerpt(self, length=280):
        text = " ".join(self.body_markdown.split())
        return text[:length].rstrip()

    def get_absolute_url(self):
        return reverse("v1:article-detail", kwargs={"slug": self.slug})

    @property
    def is_published(self):
        return (
            self.status == ArticleStatus.PUBLISHED
            and self.published_at is not None
            and self.published_at <= timezone.now()
        )


class ArticleLike(TimeStampedModel):
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="likes",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="liked_articles",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["article", "user"],
                name="unique_article_like",
            )
        ]

    def __str__(self):
        return f"Like<{self.user_id} -> {self.article_id}>"


class Bookmark(TimeStampedModel):
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["article", "user"],
                name="unique_article_bookmark",
            )
        ]
        ordering = ("-created_at",)

    def __str__(self):
        return f"Bookmark<{self.user_id} -> {self.article_id}>"
