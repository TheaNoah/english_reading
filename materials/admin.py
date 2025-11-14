"""
教学资源管理后台
"""
from django.contrib import admin
from .models import Resource


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ['title', 'resource_type', 'course', 'uploaded_by', 'created_at']
    list_filter = ['resource_type']
    search_fields = ['title', 'description']
    list_select_related = ['course', 'uploaded_by']


