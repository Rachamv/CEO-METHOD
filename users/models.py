from django.db import models
from django.contrib.auth.models import User
import uuid

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(default='default.jpg', upload_to='profile_pics', null=True, blank=True)
    bio = models.TextField(blank=True, null=True)
    trading_style = models.CharField(max_length=100, blank=True, null=True)
    referral_code = models.CharField(max_length=20, unique=True, blank=True)
    referred_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='referrals')
    is_pro = models.BooleanField(default=False, help_text="Valid Pro Membership (Stripes / Crypto unlocks)")
    deletion_requested = models.BooleanField(default=False, help_text="User has requested account deletion.")

    def __str__(self):
        return f'{self.user.username} Profile'