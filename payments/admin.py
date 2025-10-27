from django.contrib import admin
from .models import Invoice, Transaction


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['id', 'student', 'course', 'amount', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['student__username', 'course__title']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['invoice', 'payment_method', 'transaction_id', 'created_at']
    list_filter = ['payment_method']
    search_fields = ['transaction_id']


