from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from .models import Profile

class ProfileInline(admin.StackedInline):
    model = Profile
    fk_name = 'user'
    can_delete = False
    verbose_name_plural = 'Profile'

class CustomUserAdmin(UserAdmin):
    inlines = (ProfileInline, )
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_referrer', 'deletion_requested')

    def get_referrer(self, instance):
        try:
            if instance.profile.referred_by:
                return instance.profile.referred_by.email
        except Exception:
            pass
        return 'None'
    get_referrer.short_description = 'Referred By'

    def deletion_requested(self, instance):
        try:
            return instance.profile.deletion_requested
        except Exception:
            return False
    deletion_requested.boolean = True
    deletion_requested.short_description = 'Deletion Requested'

    actions = ['archive_users']

    def archive_users(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, "Selected users have been archived (deactivated).")
    archive_users.short_description = "Archive selected users"

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'referral_code', 'referred_by')
    list_filter = ('referred_by',)
    search_fields = ('user__username', 'user__email', 'referral_code')