"""
教学资源模型
"""
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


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
    resource_type = models.CharField('资源类型', max_length=20, choices=RESOURCE_TYPES)
    file = models.FileField('文件', upload_to='resources/', blank=True, null=True)
    video_url = models.URLField('视频链接', blank=True, null=True)
    file_size = models.BigIntegerField('文件大小(字节)', default=0, help_text='文件大小，用于显示和限制')
    download_count = models.IntegerField('下载次数', default=0, help_text='统计资源使用情况')
    
    # 关联课程（必填，资源必须关联到某个课程）
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.CASCADE,
        related_name='resources',
        verbose_name='所属课程',
        null=True,
        blank=False
    )
    
    # 上传者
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
        indexes = [
            models.Index(fields=['course', '-created_at']),
            models.Index(fields=['uploaded_by', '-created_at']),
            models.Index(fields=['resource_type']),
        ]
    
    def __str__(self):
        return self.title
