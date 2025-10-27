"""
数据分析模型
"""
from django.db import models


class Statistics(models.Model):
    """统计数据"""
    date = models.DateField('日期', unique=True)
    total_students = models.IntegerField('总学生数', default=0)
    total_courses = models.IntegerField('总课程数', default=0)
    total_revenue = models.DecimalField('总收入', max_digits=12, decimal_places=2, default=0)
    
    class Meta:
        db_table = 'statistics'
        verbose_name = '统计数据'
        verbose_name_plural = '统计数据'
    
    def __str__(self):
        return f"统计 - {self.date}"


