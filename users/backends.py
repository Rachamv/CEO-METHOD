from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

class EmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        try:
            # Check if the "username" parameter is actually an email
            user = UserModel.objects.filter(email__iexact=username).first()
            if not user:
                # Also fall back to checking the native username column just in case
                user = UserModel.objects.filter(username__iexact=username).first()
                if not user:
                    return None
        except Exception:
            return None
        
        if user and user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
