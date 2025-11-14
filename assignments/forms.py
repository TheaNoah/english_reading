"""
作业管理表单
"""
from django import forms
from .models import Assignment, Submission, Grade


class AssignmentForm(forms.ModelForm):
    """教师布置作业表单"""
    class Meta:
        model = Assignment
        fields = ['title', 'description', 'course', 'due_date', 'total_points']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '例如：第一单元英语阅读作业'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': '请详细描述作业要求、参考资料等'
            }),
            'course': forms.Select(attrs={
                'class': 'form-select'
            }),
            'due_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'total_points': forms.NumberInput(attrs={
                'class': 'form-control',
                'value': 100
            }),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # 教师只能选择自己的课程
        if user and user.role == 'teacher':
            from courses.models import Course
            self.fields['course'].queryset = Course.objects.filter(teacher=user, is_active=True)


class SubmissionForm(forms.ModelForm):
    """学生提交作业表单"""
    class Meta:
        model = Submission
        fields = ['attachment']
        widgets = {
            'attachment': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.txt,.jpg,.jpeg,.png',
                'required': True
            }),
        }
        labels = {
            'attachment': '作业附件'
        }
    
    def clean_attachment(self):
        attachment = self.cleaned_data.get('attachment')
        if not attachment and not self.instance.pk:
            raise forms.ValidationError('请上传作业附件')
        return attachment


class GradeForm(forms.ModelForm):
    """教师评分表单"""
    class Meta:
        model = Grade
        fields = ['score', 'feedback']
        widgets = {
            'score': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'placeholder': '请输入分数'
            }),
            'feedback': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': '请输入评语和反馈意见...'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        max_score = kwargs.pop('max_score', 100)
        super().__init__(*args, **kwargs)
        self.fields['score'].widget.attrs['max'] = max_score
        self.fields['score'].help_text = f'满分 {max_score} 分'

