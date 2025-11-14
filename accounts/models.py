"""
用户账户模型
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    自定义用户模型
    扩展Django默认用户模型，添加角色字段
    """
    ROLE_CHOICES = [
        ('student', '学生'),
        ('parent', '家长'),
        ('teacher', '教师'),
        ('admin', '管理员'),
    ]
    
    role = models.CharField(
        '角色',
        max_length=20,
        choices=ROLE_CHOICES,
        default='student',
        help_text='用户角色：学生、家长、教师或管理员'
    )
    phone = models.CharField('手机号', max_length=20, blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = '用户'
        indexes = [
            models.Index(fields=['role', 'is_active']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class StudentProfile(models.Model):
    """
    学生档案
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='student_profile',
        verbose_name='用户'
    )
    grade = models.CharField(
        '年级',
        max_length=20,
        choices=[
            ('grade1-2', '小学低年级(1-2年级)'),
            ('grade3-6', '小学高年级(3-6年级)'),
            ('grade7-9', '初中(7-9年级)'),
        ],
        default='grade1-2'
    )
    school = models.CharField('学校', max_length=100, blank=True, null=True)
    birth_date = models.DateField('出生日期', blank=True, null=True)
    parent_phone = models.CharField('家长电话', max_length=20, blank=True, null=True)
    
    class Meta:
        db_table = 'student_profiles'
        verbose_name = '学生档案'
        verbose_name_plural = '学生档案'
    
    def __str__(self):
        return f"{self.user.username} - 学生档案"


class ParentStudentRelation(models.Model):
    """
    家长-学生关系表
    """
    parent = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='children',
        verbose_name='家长'
    )
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='parents',
        verbose_name='学生'
    )
    relationship = models.CharField(
        '关系',
        max_length=20,
        default='parent',
        choices=[
            ('parent', '家长'),
            ('guardian', '监护人'),
        ]
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'parent_student_relations'
        verbose_name = '家长-学生关系'
        verbose_name_plural = '家长-学生关系'
        unique_together = [['parent', 'student']]
    
    def __str__(self):
        return f"{self.parent.username} -> {self.student.username}"


class TeacherProfile(models.Model):
    """
    教师档案
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='teacher_profile',
        verbose_name='用户'
    )
    bio = models.TextField('个人简介', blank=True, null=True)
    teaching_subjects = models.CharField('教学科目', max_length=200, blank=True, null=True)
    years_of_experience = models.IntegerField('教学年限', default=0)
    qualification = models.CharField('资质证书', max_length=200, blank=True, null=True)
    
    class Meta:
        db_table = 'teacher_profiles'
        verbose_name = '教师档案'
        verbose_name_plural = '教师档案'
    
    def __str__(self):
        return f"{self.user.username} - 教师档案"


