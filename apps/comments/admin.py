from django.contrib import admin
from mptt.admin import MPTTModelAdmin

from .models import Comment


@admin.register(Comment)
class CommentAdmin(MPTTModelAdmin):
    list_display = ("short_body", "author", "article", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("body", "author__email", "article__title")
    autocomplete_fields = ("author", "article", "parent")
    list_editable = ("is_active",)
    mptt_level_indent = 20

    @admin.display(description="Comment")
    def short_body(self, obj):
        return (obj.body[:60] + "…") if len(obj.body) > 60 else obj.body
