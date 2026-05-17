from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import Profile
import uuid

@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        # Generate a unique short referral code (e.g., first 8 chars of uuid)
        unique_code = uuid.uuid4().hex[:8].upper()
        Profile.objects.create(user=instance, referral_code=unique_code)

@receiver(post_save, sender=User)
def save_profile(sender, instance, **kwargs):
    instance.profile.save()
