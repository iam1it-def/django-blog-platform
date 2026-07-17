"""Background email delivery for the accounts app."""
from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from .models import User
from .tokens import make_email_confirm_token, make_password_reset_token


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3,
    ignore_result=True,
)
def send_email_confirmation(self, user_id: int):
    user = User.objects.filter(pk=user_id).first()
    if not user or user.is_email_confirmed:
        return

    token = make_email_confirm_token(user.pk)
    link = f"{settings.FRONTEND_URL}/auth/confirm-email?token={token}"
    send_mail(
        subject="Confirm your email address",
        message=(
            f"Welcome, {user.username}!\n\n"
            f"Please confirm your email address by visiting:\n{link}\n\n"
            f"This link expires in {settings.EMAIL_TOKEN_TTL_HOURS} hours."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3,
    ignore_result=True,
)
def send_password_reset(self, user_id: int):
    user = User.objects.filter(pk=user_id).first()
    if not user:
        return

    token = make_password_reset_token(user.pk)
    link = f"{settings.FRONTEND_URL}/auth/reset-password?token={token}"
    send_mail(
        subject="Reset your password",
        message=(
            "We received a request to reset your password.\n\n"
            f"Use the link below to choose a new one:\n{link}\n\n"
            "If you didn't request this, you can safely ignore this email."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )
