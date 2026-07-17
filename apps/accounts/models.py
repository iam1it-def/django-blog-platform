from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel

from .managers import UserManager


class UserRole(models.TextChoices):
    USER = "user", _("User")
    AUTHOR = "author", _("Author")
    ADMIN = "admin", _("Admin")


class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel):
    """Email-authenticated user with a coarse-grained role."""

    email = models.EmailField(_("email address"), unique=True)
    username = models.CharField(max_length=50, unique=True)
    role = models.CharField(
        max_length=16,
        choices=UserRole.choices,
        default=UserRole.USER,
        db_index=True,
    )
    is_email_confirmed = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")

    def __str__(self):
        return self.email

    @property
    def is_author(self):
        return self.role in (UserRole.AUTHOR, UserRole.ADMIN)

    def promote_to_author(self):
        if self.role == UserRole.USER:
            self.role = UserRole.AUTHOR
            self.save(update_fields=["role", "updated_at"])


class Profile(TimeStampedModel):
    """Public-facing profile data kept separate from auth concerns."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    display_name = models.CharField(max_length=80, blank=True)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return f"Profile<{self.user.email}>"
