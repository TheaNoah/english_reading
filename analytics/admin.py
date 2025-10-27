from django.contrib import admin
from .models import Statistics


@admin.register(Statistics)
class StatisticsAdmin(admin.ModelAdmin):
    list_display = ['date', 'total_students', 'total_courses', 'total_revenue']
    list_filter = ['date']


