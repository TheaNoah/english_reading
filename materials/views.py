"""
教学资源视图
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Resource
from .forms import ResourceForm
from courses.models import Course, Enrollment
from accounts.models import ParentStudentRelation


def resource_list(request):
    """资源列表（支持筛选）"""
    resources = Resource.objects.select_related('course', 'uploaded_by').all()

    # 筛选条件
    course_id = request.GET.get('course')
    teacher_id = request.GET.get('teacher')
    rtype = request.GET.get('type')

    if course_id:
        resources = resources.filter(course_id=course_id)
    if teacher_id:
        resources = resources.filter(uploaded_by_id=teacher_id)
    if rtype:
        resources = resources.filter(resource_type=rtype)

    # 权限控制
    available_courses = Course.objects.none()
    if not request.user.is_authenticated:
        resources = Resource.objects.none()
    elif request.user.role == 'teacher':
        available_courses = Course.objects.filter(teacher=request.user)
        resources = resources.filter(uploaded_by=request.user)
    elif request.user.role == 'student':
        enrolled_courses = Enrollment.objects.filter(
            student=request.user,
            status__in=['paid', 'completed']
        ).values_list('course_id', flat=True)
        available_courses = Course.objects.filter(id__in=enrolled_courses)
        resources = resources.filter(course_id__in=enrolled_courses)
    elif request.user.role == 'parent':
        child_ids = ParentStudentRelation.objects.filter(parent=request.user).values_list('student_id', flat=True)
        enrolled_courses = Enrollment.objects.filter(
            student_id__in=child_ids,
            status__in=['paid', 'completed']
        ).values_list('course_id', flat=True)
        available_courses = Course.objects.filter(id__in=enrolled_courses)
        resources = resources.filter(course_id__in=enrolled_courses)
    elif request.user.is_staff or request.user.is_superuser:
        available_courses = Course.objects.all()
    else:
        resources = Resource.objects.none()

    context = {
        'resources': resources,
        'course_id': course_id or '',
        'teacher_id': teacher_id or '',
        'rtype': rtype or '',
        'available_courses': available_courses,
        'resource_type_choices': Resource.RESOURCE_TYPES,
    }
    return render(request, 'materials/list.html', context)


@login_required
def resource_upload(request, course_id=None):
    """教师上传资源"""
    if request.user.role != 'teacher':
        messages.error(request, '只有教师可以上传资源')
        return redirect('materials:list')

    course = None
    if course_id:
        course = get_object_or_404(Course, pk=course_id, teacher=request.user)

    if request.method == 'POST':
        form = ResourceForm(request.POST, request.FILES, user=request.user, course_id=course_id)
        if form.is_valid():
            resource = form.save(commit=False)
            resource.uploaded_by = request.user
            if hasattr(resource, 'category'):
                resource.category = None
            if hasattr(resource, 'is_public'):
                resource.is_public = False
            resource.save()
            messages.success(request, '资源上传成功')
            if course:
                return redirect('courses:detail', pk=course.id)
            return redirect('materials:list')
    else:
        form = ResourceForm(user=request.user, course_id=course_id)
    
    context = {
        'form': form,
        'course': course,
    }
    return render(request, 'materials/upload.html', context)


@login_required
def resource_download(request, pk):
    """下载资源"""
    resource = get_object_or_404(Resource, pk=pk)
    
    # 权限检查
    if not resource.file:
        messages.error(request, '该资源没有可下载的文件')
        return redirect('materials:list')
    
    # 检查访问权限
    can_access = False
    if request.user.role == 'teacher' and resource.uploaded_by == request.user:
        can_access = True
    elif request.user.role == 'student':
        # 检查学生是否已报名该课程
        is_enrolled = Enrollment.objects.filter(
            student=request.user,
            course=resource.course,
            status__in=['paid', 'completed']
        ).exists()
        can_access = is_enrolled
    elif request.user.role == 'parent':
        child_ids = ParentStudentRelation.objects.filter(parent=request.user).values_list('student_id', flat=True)
        can_access = Enrollment.objects.filter(
            student_id__in=child_ids,
            course=resource.course,
            status__in=['paid', 'completed']
        ).exists()
    elif request.user.is_staff or request.user.is_superuser:
        can_access = True
    
    if not can_access:
        messages.error(request, '您没有权限访问该资源')
        return redirect('materials:list')
    
    # 返回文件下载响应
    from django.http import FileResponse
    import os
    from django.conf import settings
    
    file_path = resource.file.path
    if os.path.exists(file_path):
        return FileResponse(
            open(file_path, 'rb'),
            as_attachment=True,
            filename=os.path.basename(file_path)
        )
    else:
        messages.error(request, '文件不存在')
        return redirect('materials:list')


