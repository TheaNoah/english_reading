"""
课程URL配置
"""
from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('', views.course_list, name='list'),
    path('<int:pk>/', views.course_detail, name='detail'),
    path('<int:pk>/enroll/', views.enroll_course, name='enroll'),
    path('<int:pk>/feedback/', views.submit_feedback, name='submit_feedback'),
    path('mine/', views.my_courses, name='my'),
    path('my-enrolled/', views.my_enrolled_courses, name='my_enrolled'),
    path('parent-courses/', views.parent_courses, name='parent_courses'),
    path('teacher-feedbacks/', views.teacher_feedbacks, name='teacher_feedbacks'),
    path('my-feedbacks/', views.my_feedbacks, name='my_feedbacks'),
    path('create/', views.course_create, name='create'),
    path('<int:pk>/edit/', views.course_edit, name='edit'),
]



