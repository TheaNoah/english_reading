"""
定时提醒命令
可以设置为每天运行一次，发送各类提醒通知
使用方法：python manage.py send_reminders
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from assignments.models import Assignment, Submission
from courses.models import Enrollment
from payments.models import Invoice
from notifications.models import Notification
from accounts.models import ParentStudentRelation


class Command(BaseCommand):
    help = '发送自动提醒通知'

    def handle(self, *args, **options):
        now = timezone.now()
        count = 0
        
        # 1. 作业截止前1天提醒
        tomorrow = now + timedelta(days=1)
        upcoming_assignments = Assignment.objects.filter(
            due_date__date=tomorrow.date()
        ).select_related('course', 'teacher')
        
        for assignment in upcoming_assignments:
            # 获取该课程的已报名学生
            enrollments = Enrollment.objects.filter(
                course=assignment.course,
                status__in=['paid', 'completed']
            ).select_related('student')
            
            for enrollment in enrollments:
                # 检查是否已提交
                submitted = Submission.objects.filter(
                    assignment=assignment,
                    student=enrollment.student
                ).exists()
                
                if not submitted:
                    # 提醒未提交的学生
                    Notification.objects.get_or_create(
                        user=enrollment.student,
                        title=f'作业截止提醒：{assignment.title}',
                        content=f'作业《{assignment.title}》将于明天 {assignment.due_date.strftime("%H:%M")} 截止，请尽快提交！',
                        notification_type='assignment',
                        defaults={'created_at': now}
                    )
                    count += 1
                    
                    # 同时提醒家长
                    parents = ParentStudentRelation.objects.filter(
                        student=enrollment.student
                    ).select_related('parent')
                    
                    for relation in parents:
                        Notification.objects.get_or_create(
                            user=relation.parent,
                            title=f'{enrollment.student.username} 作业截止提醒',
                            content=f'{enrollment.student.username} 的作业《{assignment.title}》将于明天截止，请提醒孩子完成',
                            notification_type='assignment',
                            defaults={'created_at': now}
                        )
                        count += 1
        
        # 2. 课程即将开始提醒（开始前3天）
        upcoming_date = now.date() + timedelta(days=3)
        from courses.models import Course
        upcoming_courses = Course.objects.filter(
            start_date=upcoming_date,
            is_active=True
        )
        
        for course in upcoming_courses:
            enrollments = Enrollment.objects.filter(
                course=course,
                status__in=['paid', 'completed']
            ).select_related('student')
            
            for enrollment in enrollments:
                Notification.objects.get_or_create(
                    user=enrollment.student,
                    title=f'课程即将开始：{course.title}',
                    content=f'您报名的课程《{course.title}》将于 {course.start_date} 开始，请做好准备！',
                    notification_type='course',
                    defaults={'created_at': now}
                )
                count += 1
        
        # 3. 订单支付到期提醒（待支付订单超过3天）
        three_days_ago = now - timedelta(days=3)
        overdue_invoices = Invoice.objects.filter(
            status='pending',
            created_at__lte=three_days_ago
        ).select_related('student', 'course')
        
        for invoice in overdue_invoices:
            # 提醒学生
            Notification.objects.get_or_create(
                user=invoice.student,
                title='订单支付提醒',
                content=f'您的课程《{invoice.course.title}》订单已超过3天未支付，金额 ¥{invoice.amount}，请尽快完成支付',
                notification_type='payment',
                defaults={'created_at': now}
            )
            count += 1
            
            # 提醒家长
            parents = ParentStudentRelation.objects.filter(
                student=invoice.student
            ).select_related('parent')
            
            for relation in parents:
                Notification.objects.get_or_create(
                    user=relation.parent,
                    title=f'{invoice.student.username} 订单支付提醒',
                    content=f'{invoice.student.username} 的课程订单已超过3天未支付，请前往订单列表完成支付',
                    notification_type='payment',
                    defaults={'created_at': now}
                )
                count += 1
        
        self.stdout.write(
            self.style.SUCCESS(f'成功发送 {count} 条提醒通知')
        )

