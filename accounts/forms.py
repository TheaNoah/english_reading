"""
用户表单
"""
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import get_user_model
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column

User = get_user_model()


class UserRegistrationForm(forms.ModelForm):
    """用户注册表单"""
    password1 = forms.CharField(
        label='密码',
        widget=forms.PasswordInput,
        help_text='至少8个字符'
    )
    password2 = forms.CharField(
        label='确认密码',
        widget=forms.PasswordInput
    )
    
    class Meta:
        model = User
        fields = ['username', 'role', 'phone']
        labels = {
            'username': '用户名',
            'role': '角色',
            'phone': '手机号',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'username',
            'role',
            'phone',
            'password1',
            'password2',
            Submit('submit', '注册', css_class='btn-primary w-100')
        )
    
    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("两次输入的密码不一致")
        return password2
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    """用户登录表单"""
    username = forms.CharField(label='用户名')
    password = forms.CharField(label='密码', widget=forms.PasswordInput)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'username',
            'password',
            Submit('submit', '登录', css_class='btn-primary w-100')
        )

