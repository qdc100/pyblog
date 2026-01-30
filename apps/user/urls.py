from django.urls import re_path
from .views import login_view, logout_view, register_view, profile_view, change_profile_view, user_profile_view, password_reset_request_view

app_name = 'user'

urlpatterns = [
    re_path(r'^login/$', login_view, name='login'),
    re_path(r'^logout', logout_view, name='logout'),
    re_path(r'^register/$', register_view, name='register'),
    re_path(r'^profile/$', profile_view, name='profile'),
    re_path(r'^profile/change/$', change_profile_view, name='change_profile'),
    re_path(r'^profile/(?P<username>[\w.+-]+)/$', user_profile_view, name='user_profile'),
    re_path(r'^password_reset_request/$', password_reset_request_view, name='password_reset_request'),
]
