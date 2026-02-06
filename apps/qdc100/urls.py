# ---------------------------
__author__ = 'zxnas'
__date__ = '2026/1/10 08:20'
# ---------------------------

from django.urls import re_path
from .views import (
    IndexView, DetailView, AboutView, NaswebView, HubView, MySearchView, LoveView, AuthorView, ImageUploadView,
    AjaxImageUploadView
)

app_name = 'qdc100'

urlpatterns = [
    # 首页
    re_path(r'^$', IndexView.as_view(template_name='index.html'), name='index'),
    re_path(r'^category/about/$', AboutView, name='about'),
    re_path(r'^category/nasweb/$', NaswebView, name='nasweb'),
    re_path(r'^category/hub/$', HubView, name='hub'),
    # 分类页面
    re_path(
        r'^category/(?P<bigslug>.*?)/(?:(?P<slug>.*?)/?)?$',
        IndexView.as_view(template_name='content.html'), name='category'),
    # 归档页面
    re_path(
        r'^date/(?P<year>\d+)/(?P<month>\d+)/$',
        IndexView.as_view(template_name='archive.html'), name='date'),
    # 标签页面
    re_path(
        r'^tag/(?P<tag>.*?)/$',
        IndexView.as_view(template_name='content.html'), name='tag'),
    # 作者页面
    re_path(r'^author/(?P<author>.*?)/$', AuthorView.as_view(), name='author'),
    # 文章详情页面
    re_path(r'^article/(?P<slug>.*?)/$', DetailView.as_view(), name='article'),
    # 全文搜索
    re_path(r'^search/$', MySearchView.as_view(), name='search'),
    # 喜欢
    re_path(r'^love/$', LoveView, name='love'),
    # 图片上传
    re_path(r'^upload/image/$', ImageUploadView, name='image_upload'),
    # AJAX 图片上传
    re_path(r'^api/upload/image/$', AjaxImageUploadView, name='ajax_image_upload'),
]
