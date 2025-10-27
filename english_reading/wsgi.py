"""
WSGI config for english_reading project.
"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'english_reading.settings')

application = get_wsgi_application()


