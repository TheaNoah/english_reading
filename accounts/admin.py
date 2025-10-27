"""
Django管理后台配置 - 用户管理
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, StudentProfile, TeacherProfile, ParentStudentRelation


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """用户管理"""
    list_display = ['username', 'email', 'role', 'phone', 'is_staff', 'is_active', 'created_at']
    list_filter = ['role', 'is_staff', 'is_active']
    search_fields = ['username', 'email', 'phone']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('额外信息', {'fields': ('role', 'phone', 'avatar')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('额外信息', {'fields': ('role', 'phone')}),
    )


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    """学生档案管理"""
    list_display = ['user', 'grade', 'school', 'parent_phone']
    list_filter = ['grade']
    search_fields = ['user__username', 'school', 'parent_phone']


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    """教师档案管理"""
    list_display = ['user', 'teaching_subjects', 'years_of_experience']
    search_fields = ['user__username', 'teaching_subjects']


@admin.register(ParentStudentRelation)
class ParentStudentRelationAdmin(admin.ModelAdmin):
    """家长-学生关系管理"""
    list_display = ['parent', 'student', 'relationship', 'created_at']
    list_filter = ['relationship']
    search_fields = ['parent__username', 'student__username']


