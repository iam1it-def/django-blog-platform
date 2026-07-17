from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import Profile, User


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    extra = 0
    fields = ("display_name", "bio", "avatar", "website", "location")


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)
    ordering = ("-date_joined",)
    list_display = ("email", "username", "role", "is_email_confirmed", "is_staff", "date_joined")
    list_filter = ("role", "is_email_confirmed", "is_staff", "is_superuser", "is_active")
    search_fields = ("email", "username")
    readonly_fields = ("date_joined", "last_login", "created_at", "updated_at")

    fieldsets = (
        (None, {"fields": ("email", "username", "password")}),
        (_("Role & status"), {"fields": ("role", "is_email_confirmed")}),
        (_("Permissions"), {
            "fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions"),
        }),
        (_("Important dates"), {"fields": ("last_login", "date_joined", "created_at", "updated_at")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "username", "role", "password1", "password2"),
        }),
    )

    actions = ["make_author"]

    @admin.action(description="Promote selected users to Author")
    def make_author(self, request, queryset):
        updated = 0
        for user in queryset:
            user.promote_to_author()
            updated += 1
        self.message_user(request, f"{updated} user(s) promoted to Author.")
