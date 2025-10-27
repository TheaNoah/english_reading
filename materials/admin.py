"""
教学资源管理后台
"""
from django.contrib import admin
from .models import ResourceCategory, Resource


@admin.register(ResourceCategory)
class ResourceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'resource_type', 'is_public', 'uploaded_by', 'created_at']
    list_filter = ['resource_type', 'is_public', 'category']
    search_fields = ['title', 'description']


