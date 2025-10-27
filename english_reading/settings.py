"""
Django settings for english_reading project.
"""
import os
from pathlib import Path
import pymysql

# 使用pymysql代替MySQLdb
pymysql.install_as_MySQLdb()

# Build paths inside the project
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-your-secret-key-change-in-production-12345'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # 第三方应用
    'crispy_forms',
    'crispy_bootstrap5',
    'django_filters',
    'django_extensions',
    
    # 本地应用
    'accounts',      # 用户管理
    'courses',       # 课程管理
    'materials',     # 教学资源
    'assignments',   # 作业管理
    'payments',      # 支付管理
    'analytics',     # 数据分析
    'notifications', # 通知系统
    'admin_panel',   # 自定义管理后台
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'english_reading.urls'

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

WSGI_APPLICATION = 'english_reading.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'english_reading_db',
        'USER': 'english_db_user',
        'PASSWORD': 'english_123',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            'charset': 'utf8mb4',
        },
    }
}

# Password validation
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
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_L10N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Crispy Forms配置
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

# 登录重定向
LOGIN_URL = '/login/'
# LOGIN_REDIRECT_URL 由登录视图根据用户角色动态决定
LOGOUT_REDIRECT_URL = '/'

# 自定义用户模型
AUTH_USER_MODEL = 'accounts.User'


# 支付网关配置（从环境变量读取）
ALIPAY_APP_ID = os.environ.get('ALIPAY_APP_ID', '')
ALIPAY_PRIVATE_KEY = os.environ.get('ALIPAY_PRIVATE_KEY', '')
ALIPAY_PUBLIC_KEY = os.environ.get('ALIPAY_PUBLIC_KEY', '')
ALIPAY_NOTIFY_URL = os.environ.get('ALIPAY_NOTIFY_URL', 'http://127.0.0.1:8000/payments/alipay/notify/')
ALIPAY_RETURN_URL = os.environ.get('ALIPAY_RETURN_URL', 'http://127.0.0.1:8000/payments/invoices/')

WECHAT_MCH_ID = os.environ.get('WECHAT_MCH_ID', '')
WECHAT_APP_ID = os.environ.get('WECHAT_APP_ID', '')
WECHAT_API_V3_KEY = os.environ.get('WECHAT_API_V3_KEY', '')
WECHAT_NOTIFY_URL = os.environ.get('WECHAT_NOTIFY_URL', 'http://127.0.0.1:8000/payments/wechat/notify/')

# 支付沙箱开关（个人测试使用，不接入真实SDK）
PAYMENT_SANDBOX = os.environ.get('PAYMENT_SANDBOX', 'true').lower() in ['1', 'true', 'yes']

