from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile, User


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Guarantee every user has a profile row."""
    if created:
        Profile.objects.get_or_create(user=instance)
