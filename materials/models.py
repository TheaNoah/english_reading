"""
教学资源模型
"""
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class ResourceCategory(models.Model):
    """资源分类"""
    name = models.CharField('分类名称', max_length=100)
    description = models.TextField('描述', blank=True, null=True)
    
    class Meta:
        db_table = 'resource_categories'
        verbose_name = '资源分类'
        verbose_name_plural = '资源分类'
    
    def __str__(self):
        return self.name


class Resource(models.Model):
    """教学资源"""
    RESOURCE_TYPES = [
        ('reading', '英语阅读材料'),
        ('exercise', '习题'),
        ('auxiliary', '辅助学习资料'),
        ('pdf', 'PDF文档'),
        ('word', 'Word文档'),
        ('video', '视频链接'),
        ('image', '图片'),
        ('other', '其他'),
    ]
    
    title = models.CharField('资源标题', max_length=200)
    description = models.TextField('描述', blank=True, null=True)
    category = models.ForeignKey(
        ResourceCategory,
        on_delete=models.SET_NULL,
        null=True,
        related_name='resources',
        verbose_name='分类'
    )
    resource_type = models.CharField('资源类型', max_length=20, choices=RESOURCE_TYPES)
    file = models.FileField('文件', upload_to='resources/', blank=True, null=True)
    video_url = models.URLField('视频链接', blank=True, null=True)
    
    # 关联课程（必填，资源必须关联到某个课程）
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.CASCADE,
        related_name='resources',
        verbose_name='所属课程',
        null=True,  # 允许null以兼容现有数据，但表单中会要求必填
        blank=False  # 表单中不允许为空
    )
    
    # 权限控制
    is_public = models.BooleanField('公开访问', default=False)
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='uploaded_resources',
        verbose_name='上传者'
    )
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'resources'
        verbose_name = '教学资源'
        verbose_name_plural = '教学资源'
    
    def __str__(self):
        return self.title
