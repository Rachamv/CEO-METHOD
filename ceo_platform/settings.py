from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'django-insecure-scaffold-key')
DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'
ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', '').split(',') if os.environ.get('DJANGO_ALLOWED_HOSTS') else []

INSTALLED_APPS = [
    'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Third party
    'widget_tweaks',
    # Local apps
    'users.apps.UsersConfig',
    'blog.apps.BlogConfig',
    'tools.apps.ToolsConfig',
    'academy.apps.AcademyConfig',
    'challenges.apps.ChallengesConfig',
    'django_summernote',
]

X_FRAME_OPTIONS = 'SAMEORIGIN'
SUMMERNOTE_THEME = 'bs4'

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'ceo_platform.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'ceo_platform.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',},
]

AUTHENTICATION_BACKENDS = [
    'users.backends.EmailBackend',
    'django.contrib.auth.backends.ModelBackend',
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_REDIRECT_URL = 'home'
LOGOUT_REDIRECT_URL = 'login'

JAZZMIN_SETTINGS = {
    "site_title": "The CEO Method Admin",
    "site_header": "The CEO Method",
    "site_brand": "The CEO Method",
    "site_icon": "images/ceo-logo.png",
    "site_logo": "images/ceo-logo.png",
    "login_logo": "images/ceo-logo.png",
    "login_logo_dark": "images/ceo-logo.png",
    "site_logo_classes": "img-fluid",
    "welcome_sign": "Welcome to The CEO Method. Log in with your Admin Email.",
    "copyright": "The CEO Method Ltd",
    "search_model": ["auth.User", "academy.Course", "challenges.TradingAccount", "challenges.Trade"],
    "show_ui_builder": False,
    "topmenu_links": [
        {"name": "Home", "url": "admin:index", "permissions": ["auth.view_user"]},
        {"name": "Return to Live Site", "url": "/", "new_window": False},
    ],
    "usermenu_links": [
        {"name": "Return to Dashboard", "url": "/", "icon": "fas fa-arrow-left"}
    ],
    "icons": {
        "auth": "fas fa-users-cog",
        "auth.user": "fas fa-user",
        "auth.Group": "fas fa-users",
        "users.Profile": "fas fa-id-card",
        "academy.Course": "fas fa-graduation-cap",
        "academy.Lesson": "fas fa-book-open",
        "challenges.TradingAccount": "fas fa-chart-line",
        "challenges.Trade": "fas fa-exchange-alt",
        "challenges.ChallengeTier": "fas fa-trophy",
        "blog.Post": "fas fa-newspaper",
    },
    "custom_css": "css/admin_custom.css",
}

JAZZMIN_UI_TWEAKS = {
    "theme": "darkly",
    "dark_mode_theme": "darkly",
}

# Stripe Configuration (Test Keys format)
STRIPE_PUBLIC_KEY = os.environ.get('STRIPE_PUBLIC_KEY', 'pk_test_dummy_key')
STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY', 'sk_test_dummy_key')
STRIPE_WEBHOOK_SECRET = os.environ.get('STRIPE_WEBHOOK_SECRET', 'whsec_dummy_key')
STRIPE_PRO_PRICE_ID = os.environ.get('STRIPE_PRO_PRICE_ID', 'price_dummy_pro_subscription')

# Alpha Vantage Integration
ALPHA_VANTAGE_API_KEY = os.environ.get('ALPHA_VANTAGE_API_KEY', 'MOCZSF3NY6O6HAPU')

# Twelve Data Integration
TWELVEDATA_API_KEY = os.environ.get('TWELVEDATA_API_KEY', '16031867bf5743bda3308e64302529e7')

# Google Gemini AI Integration
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', 'AIzaSyCr9_YXDUYEeMjl3bWPPKUCZlmV-FeqmZw')
