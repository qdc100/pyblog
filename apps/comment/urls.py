# -*- coding: utf-8 -*-
from django.urls import re_path
from .views import add_comment_view

app_name = 'comment'

urlpatterns = [
    re_path(r'^add/$', add_comment_view, name='add_comment'),
]
