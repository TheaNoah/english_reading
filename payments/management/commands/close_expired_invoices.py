from django.core.management.base import BaseCommand
from django.utils import timezone
from payments.models import Invoice
from courses.models import Enrollment


class Command(BaseCommand):
    help = '关闭已过期且未支付的订单，并同步报名状态'

    def handle(self, *args, **options):
        now = timezone.now()
        qs = Invoice.objects.filter(status='pending', expires_at__isnull=False, expires_at__lt=now)
        count = 0
        for inv in qs:
            inv.status = 'closed'
            inv.closed_at = now
            inv.save(update_fields=['status', 'closed_at'])
            try:
                enrollment = Enrollment.objects.get(student=inv.student, course=inv.course)
                if enrollment.status == 'pending':
                    enrollment.status = 'cancelled'
                    enrollment.save(update_fields=['status'])
            except Enrollment.DoesNotExist:
                pass
            count += 1
        self.stdout.write(self.style.SUCCESS(f'已关闭订单：{count}'))
















