from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('invoices/', views.invoice_list, name='invoice_list'),
    path('invoices/<int:invoice_id>/', views.invoice_detail, name='invoice_detail'),
    path('invoices/<int:invoice_id>/pay-page/', views.pay_page, name='pay_page'),
    path('invoices/<int:invoice_id>/status/', views.invoice_status, name='invoice_status'),
    path('invoices/<int:invoice_id>/pay/', views.pay_invoice, name='pay_invoice'),
    path('invoices/<int:invoice_id>/cancel/', views.cancel_invoice, name='cancel_invoice'),
    path('invoices/<int:invoice_id>/refund/', views.refund_invoice, name='refund_invoice'),
    path('invoices/<int:invoice_id>/create-trade/', views.create_trade, name='create_trade'),
    path('alipay/notify/', views.alipay_notify, name='alipay_notify'),
    path('wechat/notify/', views.wechat_notify, name='wechat_notify'),
    path('transactions/<int:invoice_id>/', views.transaction_detail, name='transaction_detail'),
    path('callbacks/', views.callback_list, name='callback_list'),
    path('callbacks/<int:log_id>/', views.callback_detail, name='callback_detail'),
]


