"""
课程管理后台
"""
from django.contrib import admin
from .models import Course, Enrollment, CourseSchedule


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'teacher', 'grade_level', 'difficulty', 'price', 'is_active']
    list_filter = ['grade_level', 'difficulty', 'is_active']
    search_fields = ['title', 'teacher__username']
    readonly_fields = ['created_at', 'updated_at', 'current_students']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'status', 'enrolled_at']
    list_filter = ['status']
    search_fields = ['student__username', 'course__title']


@admin.register(CourseSchedule)
class CourseScheduleAdmin(admin.ModelAdmin):
    list_display = ['course', 'get_day_of_week_display', 'start_time', 'end_time', 'classroom']
    list_filter = ['day_of_week']


