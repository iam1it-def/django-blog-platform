from rest_framework import permissions

from apps.accounts.models import UserRole


class IsAuthorOrReadOnly(permissions.BasePermission):
    """Allow safe methods to anyone; writes only to authors and admins."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.role in (UserRole.AUTHOR, UserRole.ADMIN)
        )


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Object-level check: only the owner may modify the object."""

    owner_field = "author"

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.is_staff:
            return True
        return getattr(obj, self.owner_field, None) == request.user
