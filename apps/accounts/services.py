"""Application services for the accounts domain.

Views stay thin: they validate input and delegate all state changes here. This
keeps business rules in one place and independent of the HTTP layer.
"""
from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework_simplejwt.tokens import RefreshToken

from .tasks import send_email_confirmation, send_password_reset
from .tokens import read_email_confirm_token, read_password_reset_token

User = get_user_model()


def tokens_for_user(user) -> dict:
    refresh = RefreshToken.for_user(user)
    return {"refresh": str(refresh), "access": str(refresh.access_token)}


@transaction.atomic
def register_user(*, email: str, username: str, password: str):
    user = User.objects.create_user(email=email, username=username, password=password)
    # Delivery is offloaded so registration responds immediately.
    send_email_confirmation.delay(user.pk)
    return user


def confirm_email(*, token: str):
    user_id = read_email_confirm_token(token)
    if user_id is None:
        return None
    user = User.objects.filter(pk=user_id).first()
    if user and not user.is_email_confirmed:
        user.is_email_confirmed = True
        user.save(update_fields=["is_email_confirmed", "updated_at"])
    return user


def request_password_reset(*, email: str) -> None:
    """Trigger a reset email. Silent on unknown addresses to avoid leaking
    which emails are registered."""
    user = User.objects.filter(email__iexact=email).first()
    if user is not None:
        send_password_reset.delay(user.pk)


def reset_password(*, token: str, new_password: str):
    user_id = read_password_reset_token(token)
    if user_id is None:
        return None
    user = User.objects.filter(pk=user_id).first()
    if user is not None:
        user.set_password(new_password)
        user.save(update_fields=["password", "updated_at"])
    return user
