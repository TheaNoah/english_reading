"""
教学资源表单
"""
from django import forms
from .models import Resource
from courses.models import Course


class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = [
            'title',
            'description',
            'category',
            'resource_type',
            'file',
            'video_url',
            'course',
            'is_public',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入资源标题'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': '请输入资源描述（可选）'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'resource_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.txt,.jpg,.jpeg,.png,.mp4,.mp3'
            }),
            'video_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com/video'
            }),
            'course': forms.Select(attrs={
                'class': 'form-select'
            }),
            'is_public': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        course_id = kwargs.pop('course_id', None)
        super().__init__(*args, **kwargs)
        
        # 如果是教师，只显示该教师的课程
        if user and user.role == 'teacher':
            self.fields['course'].queryset = Course.objects.filter(teacher=user)
        else:
            self.fields['course'].queryset = Course.objects.all()
        
        # 如果指定了课程ID，设置为默认值
        if course_id:
            self.fields['course'].initial = course_id
        
        # 设置资源类型为必填
        self.fields['resource_type'].required = True
        self.fields['course'].required = True

    def clean(self):
        cleaned = super().clean()
        file = cleaned.get('file')
        video_url = cleaned.get('video_url')
        if not file and not video_url:
            raise forms.ValidationError('请上传文件或填写视频链接至少一项')
        return cleaned




