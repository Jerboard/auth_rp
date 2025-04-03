from pathlib import Path

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.redis import RedisJobStore
from apscheduler.executors.pool import ThreadPoolExecutor

from django.conf import settings

import os
from zoneinfo import ZoneInfo

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv('SECRET_KEY')

USER_BEARER = os.getenv('USER_BEARER')
ADMIN_BEARER = os.getenv('ADMIN_BEARER')

DEBUG = bool(int(os.getenv('DEBUG')))

REDIS_HOST = os.getenv('REDIS_HOST')
REDIS_PORT = os.getenv('REDIS_PORT')

PERIOD_LEN = int(os.getenv('PERIOD_LEN'))

PRODAMUS_URL = os.getenv('PRODAMUS_URL')
PRODAMUS_KEY = os.getenv('PRODAMUS_KEY')
RETURN_URL = os.getenv('RETURN_URL')

PRODAMUS_SUCCESS_URL = os.getenv('PRODAMUS_SUCCESS_UR')
PRODAMUS_RETURN_URL = os.getenv('BOT_LINK')

if DEBUG:
    ALLOWED_HOSTS = ['*']
    BOT_TOKEN = os.getenv('TEST_TOKEN')
    PRODAMUS_NOTICE_URL = os.getenv('PRODAMUS_NOTICE_URL_TEST')
    OWNER_ID = int(os.getenv('DEV_ID'))

else:
    ALLOWED_HOSTS = [os.getenv('PROJECT_IP')]
    BOT_TOKEN = os.getenv('TEST_TOKEN')
    # BOT_TOKEN = os.getenv('TOKEN')
    PRODAMUS_NOTICE_URL = os.getenv('PRODAMUS_NOTICE_URL')
    OWNER_ID = int(os.getenv('OWNER_ID'))
    # OWNER_ID = int(os.getenv('DEV_ID'))

# Application definition
INSTALLED_APPS = [
    'unfold',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'payment',
    'api_1',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    # 'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'gcp_web.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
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

WSGI_APPLICATION = 'gcp_web.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.1/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('POSTGRES_DB'),
        'USER': os.getenv('POSTGRES_USER'),
        'PASSWORD': os.getenv('POSTGRES_PASSWORD'),
        'HOST': os.getenv('DB_HOST'),
        'PORT': os.getenv('DB_PORT'),
    }}

# Настройка Redis
# redis_client = redis.StrictRedis(host=REDIS_HOST, port=REDIS_PORT, db=0)

# Настройка планировщика
jobstores = {
    'default': RedisJobStore(host=REDIS_HOST, port=REDIS_PORT, db=1)
}
executors = {
    'default': ThreadPoolExecutor(10)
}
job_defaults = {
    'coalesce': True,
    'max_instances': 3
}

scheduler = BackgroundScheduler(jobstores=jobstores, executors=executors, job_defaults=job_defaults)
scheduler.start()


# Password validation
# https://docs.djangoproject.com/en/5.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.1/topics/i18n/

LANGUAGE_CODE = 'ru-ru'

MOSCOW_TZ = ZoneInfo('Europe/Moscow')

TIME_ZONE = 'UTC'

USE_I18N = True

# USE_TZ = True
USE_TZ = False

DATETIME_FORMAT = '%H:%M %d.%m.%Y'
DATETIME_FORMAT_ISO = '"%Y-%m-%dT%H:%M:%SZ"'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

STATIC_URL = '/static/'

STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

LOG_DIR = os.path.join(BASE_DIR, 'logs')


LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'WARNING' if not settings.DEBUG else 'INFO',
            'class': 'logging.handlers.TimedRotatingFileHandler',
            'filename': os.path.join(settings.BASE_DIR, 'logs', 'django.log'),
            'when': 'midnight',
            'backupCount': 7,
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'] if not settings.DEBUG else ['file', 'console'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}



