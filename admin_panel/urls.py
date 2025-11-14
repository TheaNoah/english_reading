"""
管理后台路由
"""
from django.urls import path
from . import views

app_name = 'admin_panel'

urlpatterns = [
    # 仪表板
    path('', views.admin_dashboard, name='dashboard'),
    path('send-reminders/', views.send_reminders, name='send_reminders'),
    
    # 一、用户注册与权限管理（必须在通用路由之前）
    path('users/management/', views.user_management, name='user_management'),
    path('users/<int:pk>/freeze/', views.freeze_user, name='freeze_user'),
    path('users/<int:pk>/activate/', views.activate_user, name='activate_user'),
    
    # 二、课程设置与报名管理（必须在通用路由之前）
    path('courses/approval/', views.course_approval, name='course_approval'),
    path('courses/<int:pk>/approve/', views.approve_course, name='approve_course'),
    path('courses/<int:pk>/reject/', views.reject_course, name='reject_course'),
    path('enrollments/report/', views.enrollment_report, name='enrollment_report'),
    path('enrollments/export/', views.export_enrollments, name='export_enrollments'),
    
    # 三、课程内容与资源管理（必须在通用路由之前）
    path('resources/approval/', views.resource_approval, name='resource_approval'),
    path('resources/<int:pk>/approve/', views.approve_resource, name='approve_resource'),
    path('resources/<int:pk>/delete/', views.delete_resource, name='delete_resource'),
    path('resources/statistics/', views.resource_statistics, name='resource_statistics'),
    
    # 四、学习进度与作业管理（必须在通用路由之前）
    path('learning/progress/', views.learning_progress, name='learning_progress'),
    path('learning/progress/export/', views.export_learning_progress, name='export_learning_progress'),
    path('grades/<int:pk>/adjust/', views.adjust_grade, name='adjust_grade'),
    
    # 五、收费与支付管理（必须在通用路由之前）
    path('finance/report/', views.finance_report, name='finance_report'),
    path('finance/export/', views.export_finance_report, name='export_finance_report'),
    path('payments/audit/', views.payment_audit, name='payment_audit'),
    path('payments/<int:pk>/refund/', views.process_refund, name='process_refund'),
    
    # 六、成绩统计与分析（必须在通用路由之前）
    path('grades/statistics/', views.grade_statistics, name='grade_statistics'),
    path('teachers/performance/', views.teacher_performance, name='teacher_performance'),
    path('grades/trend/', views.grade_trend, name='grade_trend'),
    path('grades/report/', views.grade_report, name='grade_report'),
    path('grades/export/', views.export_grade_report, name='export_grade_report'),
    
    # 七、通知与提醒管理（必须在通用路由之前）
    path('notifications/create/', views.notification_create, name='notification_create'),
    path('notifications/history/', views.notification_history, name='notification_history'),
    path('notifications/bulk/', views.notification_bulk, name='notification_bulk'),
    
    # 八、教师评价与反馈管理（必须在通用路由之前）
    path('feedback/management/', views.feedback_management, name='feedback_management'),
    path('feedback/<int:pk>/delete/', views.delete_feedback, name='delete_feedback'),
    path('feedback/statistics/', views.feedback_statistics, name='feedback_statistics'),
    path('teachers/evaluation/', views.teacher_evaluation, name='teacher_evaluation'),
    
    # 通用CRUD（放在最后，避免匹配到上面的特定路由）
    path('<str:model_name>/add/', views.model_create, name='model_create'),
    path('<str:model_name>/<int:pk>/edit/', views.model_edit, name='model_edit'),
    path('<str:model_name>/<int:pk>/delete/', views.model_delete, name='model_delete'),
    path('<str:model_name>/<int:pk>/', views.model_detail, name='model_detail'),
    path('<str:model_name>/', views.model_list, name='model_list'),
]


