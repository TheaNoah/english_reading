"""
用户账户URL配置
"""
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('link-student/', views.link_student, name='link_student'),
    path('unlink-student/<int:relation_id>/', views.unlink_student, name='unlink_student'),

    path('set-admin/<int:pk>/', views.set_admin, name='set_admin'),
    path('revoke-admin/<int:pk>/', views.revoke_admin, name='revoke_admin'),
]


