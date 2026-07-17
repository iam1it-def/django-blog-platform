from django.contrib import admin
from django.utils.html import format_html

from .models import Article, ArticleLike, Bookmark, Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "slug", "article_count")
    list_filter = ("parent",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Articles")
    def article_count(self, obj):
        return obj.articles.count()


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "status", "category", "published_at", "views_count")
    list_filter = ("status", "category", "tags", "created_at")
    search_fields = ("title", "excerpt", "body_markdown")
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ("author", "category", "tags")
    date_hierarchy = "published_at"
    readonly_fields = ("views_count", "created_at", "updated_at", "html_preview")
    list_select_related = ("author", "category")
    filter_horizontal = ("tags",)

    fieldsets = (
        (None, {"fields": ("title", "slug", "author", "status", "published_at")}),
        ("Taxonomy", {"fields": ("category", "tags")}),
        ("Content", {"fields": ("excerpt", "body_markdown", "cover_image", "html_preview")}),
        ("SEO", {"fields": ("meta_title", "meta_description")}),
        ("Metrics", {"fields": ("views_count", "created_at", "updated_at")}),
    )

    @admin.display(description="Rendered preview")
    def html_preview(self, obj):
        if not obj.body_html:
            return "—"
        return format_html('<div style="max-width:640px">{}</div>', obj.body_html)


@admin.register(ArticleLike)
class ArticleLikeAdmin(admin.ModelAdmin):
    list_display = ("user", "article", "created_at")
    search_fields = ("user__email", "article__title")
    autocomplete_fields = ("user", "article")


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ("user", "article", "created_at")
    search_fields = ("user__email", "article__title")
    autocomplete_fields = ("user", "article")
