"""blog URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
"""

from django.urls import re_path, include
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from django.views.generic import TemplateView

from rest_framework.routers import DefaultRouter

# 网站地图
from apps.qdc100.sitemaps import ArticleSitemap, CategorySitemap, TagSitemap
from apps.qdc100.feeds import AllArticleRssFeed
from apps.api import views as api_views

if settings.API_FLAG:
    router = DefaultRouter()
    router.register(r'users', api_views.UserListView)
    router.register(r'articles', api_views.ArticleListView)
    router.register(r'tags', api_views.TagListView)
    router.register(r'categorys', api_views.CategoryListView)

# 网站地图
sitemaps = {
    'articles': ArticleSitemap,
    'tags': TagSitemap,
    'categories': CategorySitemap
}

urlpatterns = [
    re_path(r'^admin/', admin.site.urls),
    # 用户
    re_path(r'^accounts/', include('apps.user.urls', namespace='accounts')),
    # qdc
    re_path('', include('apps.qdc100.urls', namespace='blog')),  # blog
    # 评论
    re_path(r'^comment/', include('apps.comment.urls', namespace='comment')),  # comment
    re_path(r'^sitemap\.xml$', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),  # 网站地图
    re_path(r'^feed/$', AllArticleRssFeed(), name='rss'),   # rss订阅
    re_path(r'^robots\.txt$', TemplateView.as_view(template_name='robots.txt', content_type='text/plain')),  # robots.txt
]

# 在开发环境提供媒体文件（生产环境由 Nginx 处理）
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.API_FLAG:
    urlpatterns.append(re_path(r'^api/v1/', include(router.urls)))    # restframework
