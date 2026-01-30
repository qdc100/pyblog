"""
WSGI config for blog project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/1.11/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application
from whitenoise import WhiteNoise

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "blog.settings")

application = get_wsgi_application()

# 配置 WhiteNoise 以服务静态文件和媒体文件
application = WhiteNoise(application, root='/app/static', prefix='/static/')
application.add_files('/app/media', prefix='/media/')
