"""
修复历史订单的支付方式数据
"""
from django.core.management.base import BaseCommand
from payments.models import Invoice, Transaction
from accounts.models import User, ParentStudentRelation
import uuid


class Command(BaseCommand):
    help = '为历史订单补充支付方式、购买人和交易记录'

    def handle(self, *args, **options):
        # 为已支付但没有gateway的订单补充默认支付方式
        paid_invoices = Invoice.objects.filter(status='paid')
        
        count_gateway = 0
        count_buyer = 0
        count_transaction = 0
        
        for invoice in paid_invoices:
            updated = False
            
            # 补充支付方式
            if not invoice.gateway:
                invoice.gateway = 'wechat'
                updated = True
                count_gateway += 1
            
            # 补充购买人（查找学生的家长，如果没有则设为学生本人）
            if not invoice.buyer:
                # 先尝试找家长
                parent_relation = ParentStudentRelation.objects.filter(
                    student=invoice.student
                ).first()
                
                if parent_relation:
                    invoice.buyer = parent_relation.parent
                else:
                    # 如果没有关联家长，购买人就是学生本人
                    invoice.buyer = invoice.student
                
                updated = True
                count_buyer += 1
            
            if updated:
                invoice.save()
            
            # 创建交易记录（如果不存在）
            if not hasattr(invoice, 'transaction'):
                Transaction.objects.create(
                    invoice=invoice,
                    payment_method=invoice.gateway if invoice.gateway else 'wechat',
                    transaction_id=f'{(invoice.gateway or "WECHAT").upper()}{uuid.uuid4().hex[:16].upper()}'
                )
                count_transaction += 1
        
        self.stdout.write(
            self.style.SUCCESS(
                f'成功更新：{count_gateway} 条支付方式，'
                f'{count_buyer} 条购买人，'
                f'{count_transaction} 条交易记录'
            )
        )

