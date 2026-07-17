"""Reusable abstract models shared by the rest of the domain."""
from django.db import models
from django.utils.text import slugify


class TimeStampedModel(models.Model):
    """Adds self-managed ``created_at`` / ``updated_at`` timestamps."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ("-created_at",)


class SEOModel(models.Model):
    """Meta fields consumed by templates and social/search crawlers."""

    meta_title = models.CharField(max_length=70, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)

    class Meta:
        abstract = True


def unique_slugify(instance, value, slug_field_name="slug", max_length=255):
    """Return a slug for ``value`` that is unique for the model.

    Falls back to appending an incrementing suffix when a collision is found,
    which keeps published URLs stable even when two articles share a title.
    """
    base = slugify(value)[:max_length].strip("-") or "n-a"
    slug = base
    model = instance.__class__
    suffix = 2
    queryset = model._default_manager.all()
    if instance.pk:
        queryset = queryset.exclude(pk=instance.pk)

    while queryset.filter(**{slug_field_name: slug}).exists():
        trimmed = base[: max_length - len(str(suffix)) - 1]
        slug = f"{trimmed}-{suffix}"
        suffix += 1
    return slug
