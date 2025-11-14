from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('finance/', views.finance_report, name='finance'),
    path('finance/export/', views.export_invoices_csv, name='finance_export'),
    path('finance/export-xlsx/', views.export_invoices_xlsx, name='finance_export_xlsx'),
    path('grades/', views.grade_statistics, name='grade_statistics'),
]


