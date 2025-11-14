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
from accounts.models import ParentStudentRelation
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
    parent_children = []
    has_access = False
    
    if request.user.is_authenticated:
        if request.user.role == 'student':
            is_enrolled = Enrollment.objects.filter(
                student=request.user,
                course=course,
                status__in=['paid', 'completed']
            ).exists()
            has_access = is_enrolled
        elif request.user.role == 'teacher' and course.teacher == request.user:
            can_upload_resource = True
            has_access = True
        elif request.user.role == 'parent':
            relations = ParentStudentRelation.objects.filter(parent=request.user).select_related('student')
            for relation in relations:
                child = relation.student
                enrollment = Enrollment.objects.filter(student=child, course=course).first()
                invoice = Invoice.objects.filter(student=child, course=course).order_by('-created_at').first()
                status = 'not_enrolled'
                if enrollment and enrollment.status in ['paid', 'completed']:
                    status = 'paid'
                elif (enrollment and enrollment.status == 'pending') or (invoice and invoice.status == 'pending'):
                    status = 'pending'
                elif invoice:
                    status = invoice.status
                parent_children.append({
                    'child': child,
                    'enrollment': enrollment,
                    'invoice': invoice,
                    'status': status,
                })
            has_access = any(item['status'] == 'paid' for item in parent_children)
        elif request.user.is_staff or request.user.is_superuser:
            has_access = True
    
    # 获取课程资源
    resources = Resource.objects.filter(course=course)
    can_view_resources = has_access or can_upload_resource
    if not can_view_resources:
        resources = resources.none()
    
    # 按资源类型分组
    reading_materials = resources.filter(resource_type='reading')
    exercises = resources.filter(resource_type='exercise')
    auxiliary_materials = resources.filter(resource_type='auxiliary')
    other_resources = resources.exclude(resource_type__in=['reading', 'exercise', 'auxiliary'])
    
    context = {
        'course': course,
        'is_enrolled': is_enrolled,
        'has_access': can_view_resources,
        'parent_children': parent_children,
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
    
    if request.user.role != 'parent':
        messages.error(request, '请使用家长账号购买课程')
        return redirect('course_detail', pk=pk)

    if request.method != 'POST':
        messages.error(request, '请选择孩子后再提交报名')
        return redirect('course_detail', pk=pk)

    child_id = request.POST.get('child_id')
    if not child_id:
        messages.error(request, '请选择需要报名课程的孩子')
        return redirect('course_detail', pk=pk)

    try:
        relation = ParentStudentRelation.objects.select_related('student').get(parent=request.user, student_id=child_id)
    except ParentStudentRelation.DoesNotExist:
        messages.error(request, '未找到该孩子的关联信息')
        return redirect('course_detail', pk=pk)

    child = relation.student

    enrollment, created = Enrollment.objects.get_or_create(
        student=child,
        course=course,
        defaults={'status': 'pending'}
    )

    if enrollment.status in ['paid', 'completed']:
        messages.info(request, f'{child.username} 已报名该课程，无需重复购买')
        return redirect('payments:invoice_list')

    if enrollment.status == 'cancelled':
        enrollment.status = 'pending'
        enrollment.save(update_fields=['status'])

    invoice = Invoice.objects.filter(student=child, course=course, status='pending').order_by('-created_at').first()
    if not invoice:
        invoice = Invoice.objects.create(
            student=child,
            course=course,
            amount=course.price,
            status='pending'
        )
    else:
        if invoice.amount != course.price:
            invoice.amount = course.price
            invoice.save(update_fields=['amount'])

    messages.success(request, f'已为 {child.username} 生成待支付订单，请前往订单列表完成支付')
    return redirect('payments:invoice_list')


@login_required
def my_courses(request):
    """教师我的课程列表"""
    if request.user.role != 'teacher':
        messages.error(request, '只有教师可以访问该页面')
        return redirect('courses:list')
    courses = Course.objects.filter(teacher=request.user)
    return render(request, 'courses/my_courses.html', { 'courses': courses })


@login_required
def my_enrolled_courses(request):
    """学生我的课程列表（已报名的课程）"""
    if request.user.role != 'student':
        messages.error(request, '只有学生可以访问该页面')
        return redirect('courses:list')
    
    # 获取学生已报名的课程
    enrollments = Enrollment.objects.filter(
        student=request.user,
        status__in=['paid', 'completed']
    ).select_related('course', 'course__teacher').order_by('-enrolled_at')
    
    return render(request, 'courses/student_courses.html', { 'enrollments': enrollments })


@login_required
def parent_courses(request):
    """家长查看孩子的课程列表"""
    if request.user.role != 'parent':
        messages.error(request, '只有家长可以访问该页面')
        return redirect('courses:list')
    
    # 获取所有孩子
    relations = ParentStudentRelation.objects.filter(
        parent=request.user
    ).select_related('student')
    
    children_courses = []
    for relation in relations:
        child = relation.student
        enrollments = Enrollment.objects.filter(
            student=child,
            status__in=['paid', 'completed']
        ).select_related('course', 'course__teacher').order_by('-enrolled_at')
        
        if enrollments.exists():
            children_courses.append({
                'child': child,
                'enrollments': enrollments
            })
    
    return render(request, 'courses/parent_courses.html', { 'children_courses': children_courses })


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


@login_required
def submit_feedback(request, pk):
    """学生或家长提交评价"""
    course = get_object_or_404(Course, pk=pk)
    
    # 权限检查
    can_feedback = False
    if request.user.role == 'student':
        can_feedback = Enrollment.objects.filter(
            student=request.user,
            course=course,
            status__in=['paid', 'completed']
        ).exists()
    elif request.user.role == 'parent':
        # 家长只要有孩子报名了该课程就可以评价
        child_ids = ParentStudentRelation.objects.filter(
            parent=request.user
        ).values_list('student_id', flat=True)
        can_feedback = Enrollment.objects.filter(
            student_id__in=child_ids,
            course=course,
            status__in=['paid', 'completed']
        ).exists()
    
    if not can_feedback:
        messages.error(request, '您没有权限评价该课程')
        return redirect('courses:detail', pk=pk)
    
    # 检查是否已评价
    from admin_panel.models import Feedback
    existing = Feedback.objects.filter(
        submitter=request.user,
        course=course,
        teacher=course.teacher
    ).first()
    
    if request.method == 'POST':
        rating = request.POST.get('rating')
        content = request.POST.get('content')
        
        if not rating or not content:
            messages.error(request, '请填写完整的评价信息')
            return redirect('courses:submit_feedback', pk=pk)
        
        if existing:
            existing.rating = int(rating)
            existing.content = content
            existing.save()
            messages.success(request, '评价已更新')
        else:
            Feedback.objects.create(
                submitter=request.user,
                submitter_role=request.user.role,
                teacher=course.teacher,
                course=course,
                rating=int(rating),
                content=content
            )
            messages.success(request, '评价提交成功')
        
        return redirect('courses:detail', pk=pk)
    
    context = {
        'course': course,
        'existing_feedback': existing
    }
    return render(request, 'courses/feedback_form.html', context)


@login_required
def teacher_feedbacks(request):
    """教师查看收到的评价"""
    if request.user.role != 'teacher':
        messages.error(request, '只有教师可以访问该页面')
        return redirect('accounts:home')
    
    from admin_panel.models import Feedback
    from django.core.paginator import Paginator
    
    feedbacks = Feedback.objects.filter(
        teacher=request.user
    ).select_related('submitter', 'course').order_by('-created_at')
    
    paginator = Paginator(feedbacks, 10)
    page = request.GET.get('page', 1)
    feedbacks_page = paginator.get_page(page)
    
    context = {
        'feedbacks': feedbacks_page
    }
    return render(request, 'courses/feedback_list.html', context)


@login_required
def my_feedbacks(request):
    """学生或家长查看自己提交的评价"""
    if request.user.role not in ['student', 'parent']:
        messages.error(request, '只有学生和家长可以访问该页面')
        return redirect('accounts:home')
    
    from admin_panel.models import Feedback
    from django.core.paginator import Paginator
    
    feedbacks = Feedback.objects.filter(
        submitter=request.user
    ).select_related('teacher', 'course').order_by('-created_at')
    
    paginator = Paginator(feedbacks, 10)
    page = request.GET.get('page', 1)
    feedbacks_page = paginator.get_page(page)
    
    # 获取可评价的课程列表
    if request.user.role == 'student':
        available_courses = Course.objects.filter(
            enrollments__student=request.user,
            enrollments__status__in=['paid', 'completed']
        ).distinct()
    else:  # parent
        child_ids = ParentStudentRelation.objects.filter(
            parent=request.user
        ).values_list('student_id', flat=True)
        available_courses = Course.objects.filter(
            enrollments__student_id__in=child_ids,
            enrollments__status__in=['paid', 'completed']
        ).distinct()
    
    context = {
        'feedbacks': feedbacks_page,
        'available_courses': available_courses,
    }
    return render(request, 'courses/my_feedbacks.html', context)

