"""
用户账户视图
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.contrib.auth import get_user_model
from .forms import UserRegistrationForm, UserLoginForm

User = get_user_model()


def home(request):
    """首页"""
    # 如果管理员已登录，自动跳转到管理后台
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_panel:dashboard')
    return render(request, 'home.html')


def register(request):
    """用户注册"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.email = ''  # 不保存邮箱
            user.save()
            login(request, user)
            messages.success(request, '注册成功！')
            return redirect('accounts:home')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def user_login(request):
    """用户登录"""
    if request.user.is_authenticated:
        # 根据用户角色重定向
        if request.user.is_staff:
            return redirect('admin_panel:dashboard')
        return redirect('accounts:home')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'欢迎回来，{user.username}！')
            
            # 根据用户角色重定向到不同页面
            next_url = request.GET.get('next', '')
            if next_url:
                return redirect(next_url)
            elif user.is_staff:
                # 管理员登录后直接进入管理后台
                return redirect('admin_panel:dashboard')
            else:
                return redirect('accounts:home')
    else:
        form = UserLoginForm(request)
    
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def user_logout(request):
    """用户登出"""
    logout(request)
    messages.info(request, '您已成功登出。')
    return redirect('accounts:login')


@login_required
def profile(request):
    """用户个人资料"""
    return render(request, 'accounts/profile.html')


@login_required
def link_student(request):
    """家长关联孩子"""
    from accounts.models import ParentStudentRelation, StudentProfile
    
    if request.user.role != 'parent':
        messages.error(request, '只有家长可以关联孩子')
        return redirect('accounts:profile')
    
    parent = request.user
    linked_students = []
    
    # 获取已关联的孩子
    for relation in parent.children.all():
        linked_students.append({
            'username': relation.student.username,
            'email': relation.student.email,
            'grade': relation.student.student_profile.grade if hasattr(relation.student, 'student_profile') else '',
            'relationship': relation.get_relationship_display(),
            'created_at': relation.created_at,
            'relation_id': relation.id
        })
    
    if request.method == 'POST':
        student_username = request.POST.get('student_username', '').strip()
        relationship = request.POST.get('relationship', 'parent')
        
        if not student_username:
            messages.error(request, '请输入学生的用户名')
        else:
            try:
                # 查找学生
                student = User.objects.get(username=student_username, role='student')
                
                # 检查是否已关联
                existing = ParentStudentRelation.objects.filter(
                    parent=parent,
                    student=student
                ).first()
                
                if existing:
                    messages.warning(request, f'您已经关联了学生 {student_username}')
                else:
                    # 创建关联
                    ParentStudentRelation.objects.create(
                        parent=parent,
                        student=student,
                        relationship=relationship
                    )
                    messages.success(request, f'成功关联学生 {student_username}')
                    return redirect('accounts:link_student')
            
            except User.DoesNotExist:
                messages.error(request, f'找不到学生: {student_username}，请检查用户名是否正确')
            except Exception as e:
                messages.error(request, f'关联失败: {str(e)}')
    
    context = {
        'linked_students': linked_students,
    }
    return render(request, 'accounts/link_student.html', context)


@login_required
def unlink_student(request, relation_id):
    """家长取消关联"""
    from accounts.models import ParentStudentRelation
    
    if request.user.role != 'parent':
        messages.error(request, '只有家长可以执行此操作')
        return redirect('accounts:profile')
    
    try:
        relation = ParentStudentRelation.objects.get(
            id=relation_id,
            parent=request.user
        )
        student_name = relation.student.username
        relation.delete()
        messages.success(request, f'已取消与 {student_name} 的关联')
    except ParentStudentRelation.DoesNotExist:
        messages.error(request, '关联关系不存在')
    except Exception as e:
        messages.error(request, f'操作失败: {str(e)}')
    
    return redirect('accounts:link_student')

'''  管理员权限设置 '''

@login_required
def set_admin(request, pk):
    """设置用户为管理员（仅超级用户可操作）"""
    if not request.user.is_superuser:
        messages.error(request, '只有超级用户可以执行此操作')
        return redirect('accounts:profile')
    
    user = get_object_or_404(User, pk=pk)
    
    if request.method == 'POST':
        user.is_staff = True
        user.role = 'admin'  # 同时设置角色为管理员
        user.save()
        messages.success(request, f'用户 {user.username} 已被设置为管理员')
        return redirect('admin_panel:user_management')
    
    return redirect('admin_panel:user_management')


@login_required
def revoke_admin(request, pk):
    """撤销管理员权限（仅超级用户可操作）"""
    if not request.user.is_superuser:
        messages.error(request, '只有超级用户可以执行此操作')
        return redirect('accounts:profile')
    
    user = get_object_or_404(User, pk=pk)
    
    # 防止撤销超级用户自己的权限
    if user.is_superuser:
        messages.error(request, '不能撤销超级用户的权限')
        return redirect('admin_panel:user_management')
    
    if request.method == 'POST':
        user.is_staff = False
        user.save()
        messages.success(request, f'已撤销 {user.username} 的管理员权限')
        return redirect('admin_panel:user_management')
    
    return redirect('admin_panel:user_management')