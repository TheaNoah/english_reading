from django.contrib import admin
from .models import Assignment, Submission, Grade


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'teacher', 'due_date', 'total_points']
    list_filter = ['course', 'teacher']
    search_fields = ['title']


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ['assignment', 'student', 'status', 'submitted_at']
    list_filter = ['status']
    search_fields = ['student__username', 'assignment__title']


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ['submission', 'score', 'graded_by', 'created_at']
    search_fields = ['submission__student__username']


