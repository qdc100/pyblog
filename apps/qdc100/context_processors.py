# -*- coding: utf-8 -*-

from django.conf import settings


# 自定义上下文管理器
def settings_info(request):
    protocol = 'https' if request.is_secure() else 'http'
    domain = request.get_host().split(':')[0]  # 移除端口号
    return {
        'site_end_title': settings.SITE_END_TITLE,
        'site_description': settings.SITE_DESCRIPTION,
        'site_keywords': settings.SITE_KEYWORDS,
        'protocol': protocol,
        'domain': domain,
    }
