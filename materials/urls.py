from django.urls import path
from . import views

app_name = 'materials'

urlpatterns = [
    path('', views.resource_list, name='list'),
    path('upload/', views.resource_upload, name='upload'),
    path('upload/course/<int:course_id>/', views.resource_upload, name='upload_for_course'),
    path('<int:pk>/download/', views.resource_download, name='download'),
]
