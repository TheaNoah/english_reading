"""
成绩统计分析表单
"""
from django import forms
from courses.models import Course
from accounts.models import User


class GradeStatisticsFilterForm(forms.Form):
    """成绩统计筛选表单"""
    course = forms.ModelChoiceField(
        queryset=Course.objects.all(),
        required=False,
        empty_label='全部课程',
        label='课程',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    teacher = forms.ModelChoiceField(
        queryset=User.objects.filter(role='teacher'),
        required=False,
        empty_label='全部教师',
        label='教师',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    grade_level = forms.ChoiceField(
        choices=[('', '全部年级')] + Course.GRADE_CHOICES,
        required=False,
        label='年级',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

