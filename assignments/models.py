"""
作业管理模型
"""
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Assignment(models.Model):
    """作业"""
    title = models.CharField('作业标题', max_length=200)
    description = models.TextField('作业描述')
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.CASCADE,
        related_name='assignments',
        verbose_name='课程'
    )
    teacher = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_assignments',
        verbose_name='发布教师'
    )
    due_date = models.DateTimeField('截止日期')
    total_points = models.IntegerField('总分', default=100)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'assignments'
        verbose_name = '作业'
        verbose_name_plural = '作业'
        indexes = [
            models.Index(fields=['-due_date']),
            models.Index(fields=['course', '-created_at']),
        ]
    
    def __str__(self):
        return self.title


class Submission(models.Model):
    """作业提交"""
    STATUS_CHOICES = [
        ('submitted', '已提交'),
        ('graded', '已评分'),
        ('returned', '已退回'),
    ]
    
    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name='submissions',
        verbose_name='作业'
    )
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='submissions',
        verbose_name='学生'
    )
    content = models.TextField('提交内容', blank=True, default='')
    attachment = models.FileField('附件', upload_to='submissions/', blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='submitted')
    submitted_at = models.DateTimeField('提交时间', auto_now_add=True)
    graded_at = models.DateTimeField('评分时间', blank=True, null=True)
    is_late = models.BooleanField('是否迟交', default=False, help_text='提交时间晚于截止日期')
    
    class Meta:
        db_table = 'submissions'
        verbose_name = '作业提交'
        verbose_name_plural = '作业提交'
        unique_together = [['assignment', 'student']]
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['assignment', '-submitted_at']),
        ]
    
    def save(self, *args, **kwargs):
        """保存时自动判断是否迟交"""
        if self.assignment and self.submitted_at:
            from django.utils import timezone
            if self.submitted_at > self.assignment.due_date:
                self.is_late = True
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.student.username} - {self.assignment.title}"


class Grade(models.Model):
    """成绩"""
    submission = models.OneToOneField(
        Submission,
        on_delete=models.CASCADE,
        related_name='grade',
        verbose_name='提交记录'
    )
    score = models.IntegerField('得分')
    feedback = models.TextField('教师反馈', blank=True, null=True)
    graded_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='grades_given',
        verbose_name='评分教师'
    )
    created_at = models.DateTimeField('评分时间', auto_now_add=True)
    
    class Meta:
        db_table = 'grades'
        verbose_name = '成绩'
        verbose_name_plural = '成绩'
        indexes = [
            models.Index(fields=['submission', '-created_at']),
            models.Index(fields=['score']),
        ]
    
    def __str__(self):
        return f"{self.submission.student.username} - {self.score}分"


