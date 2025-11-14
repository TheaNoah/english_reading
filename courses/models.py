"""
课程管理模型
"""
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Course(models.Model):
    """
    课程模型
    """
    GRADE_CHOICES = [
        ('grade1-2', '小学低年级(1-2年级)'),
        ('grade3-6', '小学高年级(3-6年级)'),
        ('grade7-9', '初中(7-9年级)'),
    ]
    
    DIFFICULTY_CHOICES = [
        ('basic', '基础'),
        ('intermediate', '进阶'),
        ('advanced', '高级'),
    ]
    
    title = models.CharField('课程名称', max_length=200)
    course_code = models.CharField('课程编号', max_length=50, unique=True, blank=True, null=True)
    description = models.TextField('课程描述')
    teacher = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='taught_courses',
        verbose_name='授课教师'
    )
    grade_level = models.CharField('年级', max_length=20, choices=GRADE_CHOICES)
    difficulty = models.CharField('难度等级', max_length=20, choices=DIFFICULTY_CHOICES)
    price = models.DecimalField('价格', max_digits=10, decimal_places=2, default=0)
    duration_hours = models.IntegerField('课时数', default=0)
    max_students = models.IntegerField('最大学生数', default=30)
    current_students = models.IntegerField('当前学生数', default=0)
    
    # 课程状态
    is_active = models.BooleanField('是否启用', default=True)
    start_date = models.DateField('开始日期')
    end_date = models.DateField('结束日期')
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'courses'
        verbose_name = '课程'
        verbose_name_plural = '课程'
        indexes = [
            models.Index(fields=['is_active', '-created_at']),
            models.Index(fields=['grade_level', 'difficulty']),
        ]
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        """保存时自动生成课程编号"""
        if not self.course_code:
            # 获取当前年份
            from django.utils import timezone
            year = timezone.now().year
            
            # 查找同年份的最大编号
            max_code = Course.objects.filter(
                course_code__startswith=f'COURSE-{year}'
            ).order_by('-course_code').first()
            
            if max_code and max_code.course_code:
                # 提取编号中的序号部分
                try:
                    # 格式：COURSE-YYYY-XXXX
                    parts = max_code.course_code.split('-')
                    if len(parts) >= 3:
                        last_num = int(parts[-1])
                        new_num = last_num + 1
                    else:
                        new_num = 1
                except (ValueError, IndexError):
                    new_num = 1
            else:
                new_num = 1
            
            # 生成新编号：COURSE-YYYY-XXXX (4位数字，不足补0)
            self.course_code = f'COURSE-{year}-{new_num:04d}'
            
            # 确保唯一性（如果重复，递增序号）
            while Course.objects.filter(course_code=self.course_code).exclude(pk=self.pk).exists():
                new_num += 1
                self.course_code = f'COURSE-{year}-{new_num:04d}'
        
        super().save(*args, **kwargs)


class Enrollment(models.Model):
    """
    课程报名记录
    """
    STATUS_CHOICES = [
        ('pending', '待付款'),
        ('paid', '已付款'),
        ('completed', '已完成'),
        ('cancelled', '已取消'),
    ]
    
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='course_enrollments',
        verbose_name='学生'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='enrollments',
        verbose_name='课程'
    )
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    enrolled_at = models.DateTimeField('报名时间', auto_now_add=True)
    completed_at = models.DateTimeField('完成时间', blank=True, null=True)
    
    class Meta:
        db_table = 'enrollments'
        verbose_name = '报名记录'
        verbose_name_plural = '报名记录'
        unique_together = [['student', 'course']]
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['course', 'status']),
        ]
    
    def __str__(self):
        return f"{self.student.username} - {self.course.title}"


class CourseSchedule(models.Model):
    """
    课程安排表
    """
    DAY_CHOICES = [
        (0, '周一'),
        (1, '周二'),
        (2, '周三'),
        (3, '周四'),
        (4, '周五'),
        (5, '周六'),
        (6, '周日'),
    ]
    
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='schedules',
        verbose_name='课程'
    )
    day_of_week = models.IntegerField('星期', choices=DAY_CHOICES)
    start_time = models.TimeField('开始时间')
    end_time = models.TimeField('结束时间')
    classroom = models.CharField('教室', max_length=100, blank=True, null=True)
    
    class Meta:
        db_table = 'course_schedules'
        verbose_name = '课程安排'
        verbose_name_plural = '课程安排'
    
    def __str__(self):
        return f"{self.get_day_of_week_display()} {self.start_time}-{self.end_time}"
