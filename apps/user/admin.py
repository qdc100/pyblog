from django.contrib import admin
from .models import Ouser


@admin.register(Ouser)
class OuserAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'email', 'is_active', 'is_staff', 'is_superuser', 'date_joined')
    list_filter = ('is_active', 'is_staff', 'is_superuser', 'date_joined')
    search_fields = ('username', 'email')
    ordering = ('-id',)
    fieldsets = (
        ('基本信息', {'fields': ('username', 'password', 'email')}),
        ('个人信息', {'fields': ('first_name', 'last_name', 'link', 'avatar')}),
        ('权限', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('重要日期', {'fields': ('last_login', 'date_joined')}),
    )
    readonly_fields = ('last_login', 'date_joined')
