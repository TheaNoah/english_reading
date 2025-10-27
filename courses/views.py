"""
课程视图
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Course, Enrollment
from django.db.models import Q
from .forms import CourseForm
from payments.models import Invoice
from django.utils import timezone


def course_list(request):
    """课程列表"""
    courses = Course.objects.filter(is_active=True)
    
    # 搜索和筛选
    search = request.GET.get('search', '')
    grade = request.GET.get('grade', '')
    difficulty = request.GET.get('difficulty', '')
    
    if search:
        courses = courses.filter(title__icontains=search)
    if grade:
        courses = courses.filter(grade_level=grade)
    if difficulty:
        courses = courses.filter(difficulty=difficulty)
    
    context = {
        'courses': courses,
        'search': search,
        'grade': grade,
        'difficulty': difficulty,
    }
    return render(request, 'courses/list.html', context)


def course_detail(request, pk):
    """课程详情"""
    from materials.models import Resource
    
    course = get_object_or_404(Course, pk=pk)
    is_enrolled = False
    can_upload_resource = False
    
    if request.user.is_authenticated:
        if request.user.role == 'student':
            is_enrolled = Enrollment.objects.filter(
                student=request.user,
                course=course,
                status__in=['paid', 'completed']
            ).exists()
        elif request.user.role == 'teacher' and course.teacher == request.user:
            can_upload_resource = True
    
    # 获取课程资源
    resources = Resource.objects.filter(course=course)
    
    # 权限过滤：学生只能看到公开资源或已报名课程的资源
    if request.user.is_authenticated and request.user.role == 'student':
        if is_enrolled:
            # 已报名学生可以看到所有资源
            pass
        else:
            # 未报名学生只能看到公开资源
            resources = resources.filter(is_public=True)
    elif not request.user.is_authenticated:
        # 未登录用户只能看到公开资源
        resources = resources.filter(is_public=True)
    
    # 按资源类型分组
    reading_materials = resources.filter(resource_type='reading')
    exercises = resources.filter(resource_type='exercise')
    auxiliary_materials = resources.filter(resource_type='auxiliary')
    other_resources = resources.exclude(resource_type__in=['reading', 'exercise', 'auxiliary'])
    
    context = {
        'course': course,
        'is_enrolled': is_enrolled,
        'can_upload_resource': can_upload_resource,
        'reading_materials': reading_materials,
        'exercises': exercises,
        'auxiliary_materials': auxiliary_materials,
        'other_resources': other_resources,
        'all_resources': resources,
    }
    return render(request, 'courses/detail.html', context)


@login_required
def enroll_course(request, pk):
    """报名课程"""
    course = get_object_or_404(Course, pk=pk)
    
    if request.user.role != 'student':
        messages.error(request, '只有学生可以报名课程')
        return redirect('course_detail', pk=pk)
    
    # 检查是否已报名
    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user,
        course=course,
        defaults={'status': 'pending'}
    )
    
    if created:
        # 创建待支付订单（如不存在未支付订单）
        Invoice.objects.get_or_create(
            student=request.user,
            course=course,
            defaults={
                'amount': course.price,
                'status': 'pending',
            }
        )
        messages.success(request, '报名成功，已为您生成待支付订单')
        return redirect('payments:invoice_list')
    else:
        messages.info(request, '您已报名此课程')
    
    return redirect('course_detail', pk=pk)


@login_required
def my_courses(request):
    """教师我的课程列表"""
    if request.user.role != 'teacher':
        messages.error(request, '只有教师可以访问该页面')
        return redirect('courses:list')
    courses = Course.objects.filter(teacher=request.user)
    return render(request, 'courses/my_courses.html', { 'courses': courses })


@login_required
def course_create(request):
    """教师发布课程"""
    if request.user.role != 'teacher':
        messages.error(request, '只有教师可以发布课程')
        return redirect('courses:list')
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.teacher = request.user
            course.current_students = 0
            # course_code 会在 save() 方法中自动生成
            course.save()
            messages.success(request, f'课程发布成功！课程编号：{course.course_code}')
            return redirect('courses:detail', pk=course.id)
    else:
        form = CourseForm()
    return render(request, 'courses/create.html', { 'form': form })


@login_required
def course_edit(request, pk):
    """教师编辑课程"""
    course = get_object_or_404(Course, pk=pk, teacher=request.user)
    if request.user.role != 'teacher':
        messages.error(request, '只有教师可以编辑课程')
        return redirect('courses:list')
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, '课程更新成功')
            return redirect('courses:detail', pk=course.id)
    else:
        form = CourseForm(instance=course)
    return render(request, 'courses/create.html', { 'form': form, 'is_edit': True, 'course': course })

