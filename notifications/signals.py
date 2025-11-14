"""
自动通知信号
当特定事件发生时自动创建通知
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta
from assignments.models import Assignment
from courses.models import Enrollment
from payments.models import Invoice
from .models import Notification


@receiver(post_save, sender=Assignment)
def notify_assignment_created(sender, instance, created, **kwargs):
    """教师布置新作业时，通知所有已报名学生"""
    if created:
        # 获取该课程的所有已付费学生
        from courses.models import Enrollment
        enrollments = Enrollment.objects.filter(
            course=instance.course,
            status__in=['paid', 'completed']
        ).select_related('student')
        
        for enrollment in enrollments:
            Notification.objects.create(
                user=enrollment.student,
                title=f'新作业：{instance.title}',
                content=f'教师 {instance.teacher.username} 布置了新作业《{instance.title}》，截止时间：{instance.due_date.strftime("%Y-%m-%d %H:%M")}',
                notification_type='assignment'
            )


@receiver(post_save, sender=Enrollment)
def notify_enrollment_status_change(sender, instance, created, **kwargs):
    """报名状态变化时通知学生和家长"""
    if instance.status == 'paid':
        # 通知学生
        Notification.objects.get_or_create(
            user=instance.student,
            title=f'课程开通成功',
            content=f'您已成功开通课程《{instance.course.title}》，现在可以开始学习了！',
            notification_type='course',
            defaults={'created_at': timezone.now()}
        )
        
        # 通知家长
        from accounts.models import ParentStudentRelation
        parents = ParentStudentRelation.objects.filter(
            student=instance.student
        ).select_related('parent')
        
        for relation in parents:
            Notification.objects.get_or_create(
                user=relation.parent,
                title=f'{instance.student.username} 课程开通成功',
                content=f'您为 {instance.student.username} 购买的课程《{instance.course.title}》已开通',
                notification_type='course',
                defaults={'created_at': timezone.now()}
            )


@receiver(post_save, sender=Invoice)
def notify_invoice_created(sender, instance, created, **kwargs):
    """创建订单时通知学生和家长"""
    if created and instance.status == 'pending':
        # 通知学生
        Notification.objects.create(
            user=instance.student,
            title='待支付订单',
            content=f'课程《{instance.course.title}》订单已创建，金额 ¥{instance.amount}，请尽快完成支付',
            notification_type='payment'
        )
        
        # 通知家长
        from accounts.models import ParentStudentRelation
        parents = ParentStudentRelation.objects.filter(
            student=instance.student
        ).select_related('parent')
        
        for relation in parents:
            Notification.objects.create(
                user=relation.parent,
                title=f'{instance.student.username} 的待支付订单',
                content=f'{instance.student.username} 的课程《{instance.course.title}》订单已创建，金额 ¥{instance.amount}，请前往支付',
                notification_type='payment'
            )
    
    # 支付成功通知
    elif instance.status == 'paid' and not created:
        Notification.objects.get_or_create(
            user=instance.student,
            title='支付成功',
            content=f'课程《{instance.course.title}》支付成功，金额 ¥{instance.amount}',
            notification_type='payment',
            defaults={'created_at': timezone.now()}
        )


from assignments.models import Grade

@receiver(post_save, sender=Grade)
def notify_grade_published(sender, instance, created, **kwargs):
    """教师发布成绩时通知学生和家长"""
    if created:
        student = instance.submission.student
        assignment = instance.submission.assignment
        
        # 通知学生
        Notification.objects.create(
            user=student,
            title=f'作业已批改：{assignment.title}',
            content=f'您的作业《{assignment.title}》已批改，得分：{instance.score}/{assignment.total_points}',
            notification_type='assignment'
        )
        
        # 通知家长
        from accounts.models import ParentStudentRelation
        parents = ParentStudentRelation.objects.filter(
            student=student
        ).select_related('parent')
        
        for relation in parents:
            Notification.objects.create(
                user=relation.parent,
                title=f'{student.username} 作业已批改',
                content=f'{student.username} 的作业《{assignment.title}》已批改，得分：{instance.score}/{assignment.total_points}',
                notification_type='assignment'
            )

