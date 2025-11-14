from django.db import models

from accounts.models import User
from courses.models import Course


class Feedback(models.Model):
    """教师评价反馈"""

    ROLE_CHOICES = [
        ('student', '学生'),
        ('parent', '家长'),
    ]

    submitter = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='submitted_feedbacks',
        verbose_name='提交用户'
    )
    submitter_role = models.CharField(
        '提交角色',
        max_length=20,
        choices=ROLE_CHOICES,
        default='student'
    )
    teacher = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='received_feedbacks',
        limit_choices_to={'role': 'teacher'},
        verbose_name='教师'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='feedbacks',
        verbose_name='课程'
    )
    rating = models.PositiveSmallIntegerField(
        '评分',
        null=True,
        blank=True,
        help_text='可选值 1-5，数字越高表示越满意'
    )
    content = models.TextField('反馈内容')
    created_at = models.DateTimeField('评价时间', auto_now_add=True)

    class Meta:
        db_table = 'teacher_feedbacks'
        ordering = ['-created_at']
        verbose_name = '教师评价'
        verbose_name_plural = '教师评价'
        indexes = [
            models.Index(fields=['teacher', '-created_at']),
            models.Index(fields=['course', '-created_at']),
            models.Index(fields=['submitter', '-created_at']),
            models.Index(fields=['rating']),
        ]

    def __str__(self):
        submitter = self.submitter.username if self.submitter else '匿名'
        teacher = self.teacher.username if self.teacher else '未指定教师'
        return f'{submitter} 对 {teacher} 的评价'

