"""
自定义管理后台视图 - 复制 Django Admin 功能
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import models as dj_models
from django.db.models import Q
from django.core.paginator import Paginator
from django.forms import modelform_factory
from django.apps import apps

# 导入各模型
from accounts.models import User, StudentProfile, TeacherProfile, ParentStudentRelation
from courses.models import Course, Enrollment, CourseSchedule
from payments.models import Invoice, Transaction, CallbackLog
from assignments.models import Assignment, Submission, Grade
from materials.models import Resource
from notifications.models import Notification
from .models import Feedback


def admin_required(view_func):
    """管理员权限装饰器"""
    return user_passes_test(lambda u: u.is_staff and u.is_authenticated)(view_func)


# 模型配置字典
MODEL_CONFIGS = {
    'user': {
        'model': User,
        'list_display': ['username', 'email', 'role', 'phone', 'is_staff', 'is_active', 'created_at'],
        'list_filter': ['role', 'is_staff', 'is_active'],
        'search_fields': ['username', 'email', 'phone'],
        'fields': ['username', 'email', 'first_name', 'last_name', 'role', 'phone', 'is_staff', 'is_active'],
        'detail_fields': ['username', 'email', 'first_name', 'last_name', 'role', 'phone', 'is_staff', 'is_active', 'last_login', 'date_joined', 'created_at'],
    },
    'studentprofile': {
        'model': StudentProfile,
        'list_display': ['user', 'grade', 'school', 'parent_phone'],
        'list_filter': ['grade'],
        'search_fields': ['user__username', 'school', 'parent_phone'],
    },
    'teacherprofile': {
        'model': TeacherProfile,
        'list_display': ['user', 'teaching_subjects', 'years_of_experience'],
        'search_fields': ['user__username', 'teaching_subjects'],
    },
    'parentstudentrelation': {
        'model': ParentStudentRelation,
        'list_display': ['parent', 'student', 'relationship', 'created_at'],
        'list_filter': ['relationship'],
        'search_fields': ['parent__username', 'student__username'],
    },
    'course': {
        'model': Course,
        'list_display': ['title', 'course_code', 'teacher', 'grade_level', 'difficulty', 'price', 'is_active'],
        'list_filter': ['grade_level', 'difficulty', 'is_active'],
        'search_fields': ['title', 'course_code', 'teacher__username'],
        'readonly_fields': ['created_at', 'updated_at', 'current_students'],
    },
    'enrollment': {
        'model': Enrollment,
        'list_display': ['student', 'course', 'status', 'enrolled_at'],
        'list_filter': ['status'],
        'search_fields': ['student__username', 'course__title'],
    },
    'courseschedule': {
        'model': CourseSchedule,
        'list_display': ['course', 'day_of_week', 'start_time', 'end_time', 'classroom'],
        'list_filter': ['day_of_week'],
    },
    'invoice': {
        'model': Invoice,
        'list_display': ['id', 'student', 'course', 'amount', 'status', 'gateway', 'created_at'],
        'list_filter': ['status', 'gateway'],
        'search_fields': ['student__username', 'course__title', 'out_trade_no'],
        'detail_fields': ['student', 'buyer', 'course', 'amount', 'gateway', 'status', 'created_at', 'paid_at'],
    },
    'transaction': {
        'model': Transaction,
        'list_display': ['invoice', 'payment_method', 'transaction_id', 'created_at'],
        'list_filter': ['payment_method'],
        'search_fields': ['transaction_id'],
    },
    'callbacklog': {
        'model': CallbackLog,
        'list_display': ['gateway', 'out_trade_no', 'is_valid', 'processed', 'created_at'],
        'list_filter': ['gateway', 'is_valid', 'processed'],
        'search_fields': ['out_trade_no'],
    },
    'assignment': {
        'model': Assignment,
        'list_display': ['title', 'course', 'teacher', 'due_date', 'total_points'],
        'list_filter': ['course', 'teacher'],
        'search_fields': ['title'],
    },
    'submission': {
        'model': Submission,
        'list_display': ['assignment', 'student', 'status', 'submitted_at'],
        'list_filter': ['status'],
        'search_fields': ['student__username', 'assignment__title'],
    },
    'grade': {
        'model': Grade,
        'list_display': ['submission', 'score', 'graded_by', 'created_at'],
        'search_fields': ['submission__student__username'],
    },
    'resource': {
        'model': Resource,
        'list_display': ['title', 'resource_type', 'course', 'uploaded_by', 'created_at'],
        'list_filter': ['resource_type'],
        'search_fields': ['title', 'description'],
    },
    'notification': {
        'model': Notification,
        'list_display': ['title', 'user', 'notification_type', 'is_read', 'created_at'],
        'list_filter': ['notification_type', 'is_read'],
        'search_fields': ['title', 'content'],
    },
    'feedback': {
        'model': Feedback,
        'list_display': ['submitter', 'submitter_role', 'teacher', 'course', 'rating', 'created_at'],
        'list_filter': ['submitter_role'],
        'search_fields': ['submitter__username', 'teacher__username', 'course__title', 'content'],
        'fields': ['submitter', 'submitter_role', 'teacher', 'course', 'rating', 'content'],
        'detail_fields': ['submitter', 'submitter_role', 'teacher', 'course', 'rating', 'content', 'created_at'],
    },
}


COLUMN_LABELS = {
    'id': '编号',
    'username': '用户名',
    'email': '邮箱',
    'role': '角色',
    'phone': '手机号',
    'is_staff': '管理员',
    'is_active': '启用',
    'created_at': '创建时间',
    'user': '用户',
    'grade': '年级',
    'school': '学校',
    'parent_phone': '家长电话',
    'teaching_subjects': '授课科目',
    'years_of_experience': '教龄',
    'parent': '家长',
    'student': '学生',
    'relationship': '关系',
    'title': '标题',
    'course_code': '课程编号',
    'teacher': '教师',
    'grade_level': '年级段',
    'difficulty': '难度',
    'price': '价格',
    'course': '课程',
    'status': '状态',
    'enrolled_at': '报名时间',
    'invoice': '账单',
    'payment_method': '支付方式',
    'transaction_id': '交易号',
    'gateway': '支付网关',
    'amount': '金额',
    'out_trade_no': '商户订单号',
    'processed': '已处理',
    'is_valid': '有效',
    'due_date': '截止日期',
    'total_points': '总分',
    'assignment': '作业',
    'submitted_at': '提交时间',
    'submission': '提交记录',
    'score': '成绩',
    'graded_by': '评分教师',
    'category': '分类',
    'resource_type': '资源类型',
    'uploaded_by': '上传人',
    'notification_type': '通知类型',
    'is_read': '已读',
    'start_time': '开始时间',
    'end_time': '结束时间',
    'classroom': '教室',
    'name': '名称',
    'description': '描述',
    'submitter': '提交用户',
    'submitter_role': '提交角色',
    'rating': '评分',
    'content': '反馈内容',
}


@login_required
@admin_required
def send_reminders(request):
    """手动触发发送提醒通知"""
    if request.method == 'POST':
        from django.core.management import call_command
        from io import StringIO
        
        # 捕获命令输出
        out = StringIO()
        call_command('send_reminders', stdout=out)
        result = out.getvalue()
        
        messages.success(request, f'提醒通知发送完成！{result}')
    
    return redirect('admin_panel:dashboard')


@login_required
@admin_required
def admin_dashboard(request):
    """管理后台首页"""
    from django.db.models import Count, Sum, Avg, Q
    from django.utils import timezone
    from datetime import timedelta
    
    # 基础统计
    stats = {
        'total_users': User.objects.count(),
        'total_students': User.objects.filter(role='student').count(),
        'total_teachers': User.objects.filter(role='teacher').count(),
        'total_parents': User.objects.filter(role='parent').count(),
        'total_courses': Course.objects.count(),
        'active_courses': Course.objects.filter(is_active=True).count(),
        'total_enrollments': Enrollment.objects.count(),
        'pending_enrollments': Enrollment.objects.filter(status='pending').count(),
        'paid_enrollments': Enrollment.objects.filter(status='paid').count(),
        'total_invoices': Invoice.objects.count(),
        'paid_invoices': Invoice.objects.filter(status='paid').count(),
        'pending_invoices': Invoice.objects.filter(status='pending').count(),
        'total_amount': Invoice.objects.filter(status='paid').aggregate(Sum('amount'))['amount__sum'] or 0,
        'total_resources': Resource.objects.count(),
        'total_assignments': Assignment.objects.count(),
        'total_submissions': Submission.objects.count(),
        'graded_submissions': Submission.objects.filter(status='graded').count(),
    }
    
    # 最近30天的数据
    thirty_days_ago = timezone.now() - timedelta(days=30)
    stats['recent_users'] = User.objects.filter(created_at__gte=thirty_days_ago).count()
    stats['recent_courses'] = Course.objects.filter(created_at__gte=thirty_days_ago).count()
    stats['recent_enrollments'] = Enrollment.objects.filter(enrolled_at__gte=thirty_days_ago).count()
    stats['recent_revenue'] = Invoice.objects.filter(
        status='paid',
        created_at__gte=thirty_days_ago
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # 待审核项目
    stats['pending_courses'] = Course.objects.filter(is_active=False).count()
    stats['pending_resources'] = 0  # 资源审核功能已移除
    
    return render(request, 'admin_panel/dashboard.html', {'stats': stats})


@login_required
@admin_required
def model_list(request, model_name):
    """通用列表视图"""
    if model_name not in MODEL_CONFIGS:
        messages.error(request, '无效的模型')
        return redirect('admin_panel:dashboard')
    
    config = MODEL_CONFIGS[model_name]
    model = config['model']
    queryset = model.objects.all()
    
    # 搜索
    search = request.GET.get('search', '')
    if search and 'search_fields' in config:
        q = Q()
        for field in config['search_fields']:
            q |= Q(**{f'{field}__icontains': search})
        queryset = queryset.filter(q)
    
    # 筛选
    filter_field = request.GET.get('filter')
    filter_value = request.GET.get('value')
    if filter_field and filter_value:
        queryset = queryset.filter(**{filter_field: filter_value})
    
    # 额外筛选（针对资源等）
    extra_filters = []
    if model_name == 'resource':
        course_id = request.GET.get('course', '')
        teacher_id = request.GET.get('teacher', '')
        resource_type = request.GET.get('resource_type', '')
        
        if course_id:
            queryset = queryset.filter(course_id=course_id)
        if teacher_id:
            queryset = queryset.filter(uploaded_by_id=teacher_id)
        if resource_type:
            queryset = queryset.filter(resource_type=resource_type)
        
        extra_filters = [
            {
                'name': 'course',
                'label': '课程',
                'choices': [{'value': str(course.id), 'label': course.title} for course in Course.objects.order_by('title')],
                'selected': course_id,
            },
            {
                'name': 'teacher',
                'label': '教师',
                'choices': [{'value': str(teacher.id), 'label': teacher.username} for teacher in User.objects.filter(role='teacher').order_by('username')],
                'selected': teacher_id,
            },
            {
                'name': 'resource_type',
                'label': '资源类型',
                'choices': [{'value': value, 'label': label} for value, label in Resource.RESOURCE_TYPES],
                'selected': resource_type,
            },
        ]
    
    # 排序
    order_by = request.GET.get('order_by', '-id')
    if order_by:
        queryset = queryset.order_by(order_by)
    
    # 分页
    paginator = Paginator(queryset, 25)
    page = request.GET.get('page', 1)
    objects = paginator.get_page(page)
    
    # 获取筛选选项
    filter_options = {}
    if 'list_filter' in config:
        for field_name in config['list_filter']:
            field = model._meta.get_field(field_name)
            if hasattr(field, 'choices') and field.choices:
                filter_options[field_name] = field.choices
    
    column_labels = config.get('field_labels', {})
    columns = []
    for field_name in config['list_display']:
        label = column_labels.get(field_name, COLUMN_LABELS.get(field_name, field_name.title()))
        columns.append({'name': field_name, 'label': label})
    
    query_params = request.GET.copy()
    if 'page' in query_params:
        query_params.pop('page')
    base_query = query_params.urlencode()
    
    context = {
        'model_name': model_name,
        'model_verbose': model._meta.verbose_name,
        'objects': objects,
        'config': config,
        'search': search,
        'filter_options': filter_options,
        'filter_field': filter_field,
        'filter_value': filter_value,
        'columns': columns,
        'extra_filters': extra_filters,
        'base_query': base_query,
        'column_labels': COLUMN_LABELS,
    }
    return render(request, 'admin_panel/list.html', context)


@login_required
@admin_required
def model_create(request, model_name):
    """通用创建视图"""
    if model_name not in MODEL_CONFIGS:
        messages.error(request, '无效的模型')
        return redirect('admin_panel:dashboard')
    
    config = MODEL_CONFIGS[model_name]
    model = config['model']
    
    # 动态创建表单
    fields = config.get('fields', [])
    if not fields:
        # 排除一些字段
        exclude_fields = ['id', 'created_at', 'updated_at']
        fields = [f.name for f in model._meta.fields if f.name not in exclude_fields and not f.primary_key]
    
    form_class = modelform_factory(model, fields=fields if fields else '__all__')
    
    if request.method == 'POST':
        form = form_class(request.POST, request.FILES)
        if form.is_valid():
            obj = form.save()
            messages.success(request, f'{model._meta.verbose_name}创建成功')
            return redirect('admin_panel:model_list', model_name=model_name)
    else:
        form = form_class()
    
    context = {
        'model_name': model_name,
        'model_verbose': model._meta.verbose_name,
        'form': form,
    }
    return render(request, 'admin_panel/form.html', context)


@login_required
@admin_required
def model_edit(request, model_name, pk):
    """通用编辑视图"""
    if model_name not in MODEL_CONFIGS:
        messages.error(request, '无效的模型')
        return redirect('admin_panel:dashboard')
    
    config = MODEL_CONFIGS[model_name]
    model = config['model']
    obj = get_object_or_404(model, pk=pk)
    
    # 动态创建表单
    fields = config.get('fields', [])
    if not fields:
        # 排除一些字段
        exclude_fields = ['id', 'created_at', 'updated_at']
        fields = [f.name for f in model._meta.fields if f.name not in exclude_fields and not f.primary_key]
    
    form_class = modelform_factory(model, fields=fields if fields else '__all__')
    
    if request.method == 'POST':
        form = form_class(request.POST, request.FILES, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, f'{model._meta.verbose_name}更新成功')
            return redirect('admin_panel:model_list', model_name=model_name)
    else:
        form = form_class(instance=obj)
    
    context = {
        'model_name': model_name,
        'model_verbose': model._meta.verbose_name,
        'form': form,
        'object': obj,
    }
    return render(request, 'admin_panel/form.html', context)


@login_required
@admin_required
def model_delete(request, model_name, pk):
    """通用删除视图"""
    if model_name not in MODEL_CONFIGS:
        messages.error(request, '无效的模型')
        return redirect('admin_panel:dashboard')
    
    config = MODEL_CONFIGS[model_name]
    model = config['model']
    obj = get_object_or_404(model, pk=pk)
    
    if request.method == 'POST':
        obj.delete()
        messages.success(request, f'{model._meta.verbose_name}删除成功')
        return redirect('admin_panel:model_list', model_name=model_name)
    
    context = {
        'model_name': model_name,
        'model_verbose': model._meta.verbose_name,
        'object': obj,
    }
    return render(request, 'admin_panel/delete.html', context)


@login_required
@admin_required
def model_detail(request, model_name, pk):
    """通用详情视图"""
    if model_name not in MODEL_CONFIGS:
        messages.error(request, '无效的模型')
        return redirect('admin_panel:dashboard')
    
    config = MODEL_CONFIGS[model_name]
    model = config['model']
    obj = get_object_or_404(model, pk=pk)
    
    # 详情字段
    detail_fields = config.get('detail_fields')
    if not detail_fields:
        detail_fields = [f.name for f in model._meta.fields if f.name != 'id']

    fields = []
    for field_name in detail_fields:
        try:
            field = model._meta.get_field(field_name)
        except Exception:
            continue

        if getattr(field, 'auto_created', False) and not field.concrete:
            continue

        raw_value = getattr(obj, field_name, None)
        display_value = ''
        is_image = isinstance(field, dj_models.ImageField)
        is_file = isinstance(field, dj_models.FileField) and not is_image
        file_url = ''

        if field.choices:
            display_value = getattr(obj, f'get_{field_name}_display')()
        elif isinstance(field, dj_models.DateTimeField):
            display_value = raw_value.strftime('%Y-%m-%d %H:%M') if raw_value else ''
        elif isinstance(field, dj_models.DateField):
            display_value = raw_value.strftime('%Y-%m-%d') if raw_value else ''
        elif isinstance(field, dj_models.BooleanField):
            display_value = '是' if raw_value else '否'
        elif isinstance(field, dj_models.ForeignKey):
            display_value = str(raw_value) if raw_value else ''
        elif isinstance(field, dj_models.ImageField):
            file_url = raw_value.url if raw_value else ''
        elif isinstance(field, dj_models.FileField):
            file_url = raw_value.url if raw_value else ''
            display_value = raw_value.name if raw_value else ''
        else:
            display_value = raw_value if raw_value not in (None, '') else ''

        fields.append({
            'name': field_name,
            'label': field.verbose_name,
            'value': display_value,
            'is_image': is_image and bool(file_url),
            'is_file': is_file and bool(file_url),
            'file_url': file_url,
        })

    context = {
        'model_name': model_name,
        'model_verbose': model._meta.verbose_name,
        'object': obj,
        'fields': fields,
    }
    return render(request, 'admin_panel/detail.html', context)


# ==================== 一、用户注册与权限管理 ====================

@login_required
@admin_required
def user_management(request):
    """用户管理 - 审核注册、冻结、激活"""
    users = User.objects.all().order_by('-created_at')
    
    # 筛选
    role_filter = request.GET.get('role', '')
    status_filter = request.GET.get('status', '')
    search = request.GET.get('search', '')
    
    if role_filter:
        users = users.filter(role=role_filter)
    if status_filter == 'active':
        users = users.filter(is_active=True)
    elif status_filter == 'inactive':
        users = users.filter(is_active=False)
    if search:
        users = users.filter(Q(username__icontains=search) | Q(email__icontains=search) | Q(phone__icontains=search))
    
    paginator = Paginator(users, 25)
    page = request.GET.get('page', 1)
    users_page = paginator.get_page(page)
    
    context = {
        'users': users_page,
        'role_filter': role_filter,
        'status_filter': status_filter,
        'search': search,
    }
    return render(request, 'admin_panel/user_management.html', context)


@login_required
@admin_required
def freeze_user(request, pk):
    """冻结用户"""
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.is_active = False
        user.save()
        messages.success(request, f'用户 {user.username} 已被冻结')
    return redirect('admin_panel:user_management')


@login_required
@admin_required
def activate_user(request, pk):
    """激活用户"""
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.is_active = True
        user.save()
        messages.success(request, f'用户 {user.username} 已被激活')
    return redirect('admin_panel:user_management')


# ==================== 二、课程设置与报名管理 ====================

@login_required
@admin_required
def course_approval(request):
    """课程审核"""
    courses = Course.objects.filter(is_active=False).order_by('-created_at')
    
    search = request.GET.get('search', '')
    if search:
        courses = courses.filter(Q(title__icontains=search) | Q(course_code__icontains=search))
    
    paginator = Paginator(courses, 25)
    page = request.GET.get('page', 1)
    courses_page = paginator.get_page(page)
    
    context = {
        'courses': courses_page,
        'search': search,
    }
    return render(request, 'admin_panel/course_approval.html', context)


@login_required
@admin_required
def approve_course(request, pk):
    """批准课程"""
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        course.is_active = True
        course.save()
        messages.success(request, f'课程 {course.title} 已批准')
    return redirect('admin_panel:course_approval')


@login_required
@admin_required
def reject_course(request, pk):
    """拒绝课程"""
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        # 可以添加拒绝理由等
        messages.info(request, f'课程 {course.title} 已拒绝')
    return redirect('admin_panel:course_approval')


@login_required
@admin_required
def enrollment_report(request):
    """报名统计报表"""
    from django.db.models import Count, Sum
    from django.utils import timezone
    from datetime import timedelta
    
    # 时间范围
    days = int(request.GET.get('days', 30))
    start_date = timezone.now() - timedelta(days=days)
    
    enrollments = Enrollment.objects.filter(enrolled_at__gte=start_date)
    
    # 按课程统计
    course_stats = enrollments.values('course__title', 'course__course_code').annotate(
        total=Count('id'),
        paid=Count('id', filter=Q(status='paid')),
        pending=Count('id', filter=Q(status='pending'))
    )
    
    # 按状态统计
    status_stats = enrollments.values('status').annotate(count=Count('id'))
    
    context = {
        'course_stats': course_stats,
        'status_stats': status_stats,
        'total_enrollments': enrollments.count(),
        'days': days,
    }
    return render(request, 'admin_panel/enrollment_report.html', context)


@login_required
@admin_required
def export_enrollments(request):
    """导出报名报表"""
    from django.http import HttpResponse
    import csv
    
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="enrollments.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['学生', '课程', '课程编号', '状态', '报名时间', '完成时间'])
    
    enrollments = Enrollment.objects.all().select_related('student', 'course')
    for enrollment in enrollments:
        writer.writerow([
            enrollment.student.username,
            enrollment.course.title,
            enrollment.course.course_code or '',
            enrollment.get_status_display(),
            enrollment.enrolled_at.strftime('%Y-%m-%d %H:%M:%S'),
            enrollment.completed_at.strftime('%Y-%m-%d %H:%M:%S') if enrollment.completed_at else '',
        ])
    
    return response


# ==================== 三、课程内容与资源管理 ====================

@login_required
@admin_required
def resource_approval(request):
    """资源审核 - 功能已移除，显示所有资源"""
    resources = Resource.objects.all().order_by('-created_at')
    
    search = request.GET.get('search', '')
    resource_type = request.GET.get('type', '')
    
    if search:
        resources = resources.filter(Q(title__icontains=search) | Q(description__icontains=search))
    if resource_type:
        resources = resources.filter(resource_type=resource_type)
    
    paginator = Paginator(resources, 25)
    page = request.GET.get('page', 1)
    resources_page = paginator.get_page(page)
    
    context = {
        'resources': resources_page,
        'search': search,
        'resource_type': resource_type,
    }
    return render(request, 'admin_panel/resource_approval.html', context)


@login_required
@admin_required
def approve_resource(request, pk):
    """批准资源 - 功能已移除"""
    resource = get_object_or_404(Resource, pk=pk)
    if request.method == 'POST':
        # 资源审核功能已移除，直接返回成功消息
        messages.success(request, f'资源 {resource.title} 操作完成')
    return redirect('admin_panel:resource_approval')


@login_required
@admin_required
def delete_resource(request, pk):
    """删除资源"""
    resource = get_object_or_404(Resource, pk=pk)
    if request.method == 'POST':
        resource.delete()
        messages.success(request, '资源已删除')
    return redirect('admin_panel:resource_approval')


@login_required
@admin_required
def resource_statistics(request):
    """资源统计"""
    from django.db.models import Count
    
    # 按类型统计
    type_stats = Resource.objects.values('resource_type').annotate(count=Count('id'))
    
    # 按课程统计
    course_stats = Resource.objects.values('course__title').annotate(count=Count('id'))[:10]
    
    # 按教师统计
    teacher_stats = Resource.objects.values('uploaded_by__username').annotate(count=Count('id'))[:10]
    
    context = {
        'type_stats': type_stats,
        'course_stats': course_stats,
        'teacher_stats': teacher_stats,
        'total_resources': Resource.objects.count(),
    }
    return render(request, 'admin_panel/resource_statistics.html', context)


# ==================== 四、学习进度与作业管理 ====================

@login_required
@admin_required
def learning_progress(request):
    """学习进度报表"""
    from django.db.models import Count, Avg, Q
    
    # 课程完成率
    course_completion = Enrollment.objects.values('course__title').annotate(
        total=Count('id'),
        completed=Count('id', filter=Q(status='completed'))
    )
    
    # 作业提交率
    assignment_submission = Submission.objects.values('assignment__title').annotate(
        total=Count('id'),
        graded=Count('id', filter=Q(status='graded'))
    )
    
    # 平均成绩
    avg_grade = Grade.objects.aggregate(avg=Avg('score'))['avg'] or 0
    
    context = {
        'course_completion': course_completion,
        'assignment_submission': assignment_submission,
        'avg_grade': avg_grade,
    }
    return render(request, 'admin_panel/learning_progress.html', context)


@login_required
@admin_required
def export_learning_progress(request):
    """导出学习进度报表"""
    from django.http import HttpResponse
    import csv
    
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="learning_progress.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['学生', '课程', '作业', '提交状态', '成绩', '提交时间'])
    
    submissions = Submission.objects.all().select_related('student', 'assignment', 'assignment__course')
    for submission in submissions:
        grade = Grade.objects.filter(submission=submission).first()
        writer.writerow([
            submission.student.username,
            submission.assignment.course.title,
            submission.assignment.title,
            submission.get_status_display(),
            grade.score if grade else '',
            submission.submitted_at.strftime('%Y-%m-%d %H:%M:%S'),
        ])
    
    return response


@login_required
@admin_required
def adjust_grade(request, pk):
    """调整成绩"""
    grade = get_object_or_404(Grade, pk=pk)
    if request.method == 'POST':
        new_score = request.POST.get('score')
        if new_score:
            grade.score = float(new_score)
            grade.save()
            messages.success(request, '成绩已调整')
    return redirect('admin_panel:model_detail', model_name='grade', pk=pk)


# ==================== 五、收费与支付管理 ====================

@login_required
@admin_required
def finance_report(request):
    """财务报表"""
    from django.db.models import Sum, Count
    from django.utils import timezone
    from datetime import timedelta
    
    # 时间范围
    days = int(request.GET.get('days', 30))
    start_date = timezone.now() - timedelta(days=days)
    
    # 总收入
    total_revenue = Invoice.objects.filter(
        status='paid',
        created_at__gte=start_date
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # 按课程统计收入
    course_revenue = Invoice.objects.filter(
        status='paid',
        created_at__gte=start_date
    ).values('course__title').annotate(
        revenue=Sum('amount'),
        count=Count('id')
    )
    
    # 按支付方式统计
    payment_method_stats = Transaction.objects.filter(
        created_at__gte=start_date
    ).values('payment_method').annotate(
        count=Count('id')
    )
    
    # 未缴费名单
    unpaid_invoices = Invoice.objects.filter(status='pending')
    
    context = {
        'total_revenue': total_revenue,
        'course_revenue': course_revenue,
        'payment_method_stats': payment_method_stats,
        'unpaid_invoices': unpaid_invoices[:20],
        'days': days,
    }
    return render(request, 'admin_panel/finance_report.html', context)


@login_required
@admin_required
def export_finance_report(request):
    """导出财务报表"""
    from django.http import HttpResponse
    import csv
    
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="finance_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['订单号', '学生', '课程', '金额', '状态', '支付方式', '创建时间'])
    
    invoices = Invoice.objects.all().select_related('student', 'course')
    for invoice in invoices:
        transaction = Transaction.objects.filter(invoice=invoice).first()
        writer.writerow([
            invoice.out_trade_no,
            invoice.student.username,
            invoice.course.title,
            invoice.amount,
            invoice.get_status_display(),
            transaction.get_payment_method_display() if transaction else '',
            invoice.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        ])
    
    return response


@login_required
@admin_required
def payment_audit(request):
    """支付异常审核"""
    # 查找异常订单（支付失败、重复支付等）
    failed_invoices = Invoice.objects.filter(status='pending').order_by('-created_at')
    
    # 查找重复支付
    from django.db.models import Count
    duplicate_payments = Transaction.objects.values('invoice__out_trade_no').annotate(
        count=Count('id')
    ).filter(count__gt=1)
    
    context = {
        'failed_invoices': failed_invoices,
        'duplicate_payments': duplicate_payments,
    }
    return render(request, 'admin_panel/payment_audit.html', context)


@login_required
@admin_required
def process_refund(request, pk):
    """处理退款"""
    invoice = get_object_or_404(Invoice, pk=pk)
    if request.method == 'POST':
        # 这里可以添加退款逻辑
        invoice.status = 'cancelled'
        invoice.save()
        messages.success(request, '退款已处理')
    return redirect('admin_panel:payment_audit')


# ==================== 六、成绩统计与分析 ====================

@login_required
@admin_required
def grade_statistics(request):
    """成绩统计"""
    from django.db.models import Avg, Count, Q
    
    # 各课程平均成绩
    course_avg = Grade.objects.values('submission__assignment__course__title').annotate(
        avg_score=Avg('score'),
        count=Count('id')
    )
    
    # 优秀率（>=90分）
    excellent_rate = Grade.objects.filter(score__gte=90).count() / Grade.objects.count() * 100 if Grade.objects.count() > 0 else 0
    
    # 通过率（>=60分）
    pass_rate = Grade.objects.filter(score__gte=60).count() / Grade.objects.count() * 100 if Grade.objects.count() > 0 else 0
    
    context = {
        'course_avg': course_avg,
        'excellent_rate': excellent_rate,
        'pass_rate': pass_rate,
        'total_grades': Grade.objects.count(),
    }
    return render(request, 'admin_panel/grade_statistics.html', context)


@login_required
@admin_required
def teacher_performance(request):
    """教师教学效果对比"""
    from django.db.models import Avg, Count
    
    teacher_stats = Grade.objects.values(
        'submission__assignment__teacher__username'
    ).annotate(
        avg_score=Avg('score'),
        total_assignments=Count('submission__assignment', distinct=True),
        total_grades=Count('id')
    )
    
    context = {
        'teacher_stats': teacher_stats,
    }
    return render(request, 'admin_panel/teacher_performance.html', context)


@login_required
@admin_required
def grade_trend(request):
    """学生成绩趋势分析"""
    from django.db.models import Avg
    from django.utils import timezone
    from datetime import timedelta
    
    # 按月份统计平均成绩
    monthly_avg = []
    for i in range(6):
        month_start = timezone.now() - timedelta(days=30 * (i + 1))
        month_end = timezone.now() - timedelta(days=30 * i)
        avg = Grade.objects.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        ).aggregate(avg=Avg('score'))['avg'] or 0
        monthly_avg.append({
            'month': month_start.strftime('%Y-%m'),
            'avg': avg
        })
    
    context = {
        'monthly_avg': reversed(monthly_avg),
    }
    return render(request, 'admin_panel/grade_trend.html', context)


@login_required
@admin_required
def grade_report(request):
    """成绩报表"""
    from django.db.models import Avg, Count
    
    # 汇总数据
    summary = {
        'total_grades': Grade.objects.count(),
        'avg_score': Grade.objects.aggregate(avg=Avg('score'))['avg'] or 0,
        'excellent_count': Grade.objects.filter(score__gte=90).count(),
        'pass_count': Grade.objects.filter(score__gte=60).count(),
    }
    
    context = {
        'summary': summary,
    }
    return render(request, 'admin_panel/grade_report.html', context)


@login_required
@admin_required
def export_grade_report(request):
    """导出成绩报表"""
    from django.http import HttpResponse
    import csv
    
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="grade_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['学生', '课程', '作业', '成绩', '评分教师', '评分时间'])
    
    grades = Grade.objects.all().select_related('submission__student', 'submission__assignment__course', 'submission__assignment', 'graded_by')
    for grade in grades:
        writer.writerow([
            grade.submission.student.username,
            grade.submission.assignment.course.title,
            grade.submission.assignment.title,
            grade.score,
            grade.graded_by.username if grade.graded_by else '',
            grade.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        ])
    
    return response


# ==================== 七、通知与提醒管理 ====================

@login_required
@admin_required
def notification_create(request):
    """创建通知"""
    from django.forms import modelform_factory
    
    NotificationForm = modelform_factory(Notification, fields=['user', 'title', 'content', 'notification_type'])
    
    if request.method == 'POST':
        form = NotificationForm(request.POST)
        if form.is_valid():
            notification = form.save()
            messages.success(request, '通知已创建')
            return redirect('admin_panel:model_list', model_name='notification')
    else:
        form = NotificationForm()
    
    context = {
        'form': form,
    }
    return render(request, 'admin_panel/notification_create.html', context)


@login_required
@admin_required
def notification_history(request):
    """通知历史记录"""
    notifications = Notification.objects.all().order_by('-created_at')
    
    paginator = Paginator(notifications, 25)
    page = request.GET.get('page', 1)
    notifications_page = paginator.get_page(page)
    
    context = {
        'notifications': notifications_page,
    }
    return render(request, 'admin_panel/notification_history.html', context)


@login_required
@admin_required
def notification_bulk(request):
    """群发通知"""
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        target_role = request.POST.get('target_role', '')
        target_course = request.POST.get('target_course', '')
        
        # 根据条件选择目标用户
        if target_role:
            users = User.objects.filter(role=target_role)
        elif target_course:
            course = Course.objects.get(pk=target_course)
            users = User.objects.filter(course_enrollments__course=course)
        else:
            users = User.objects.all()
        
        # 创建通知
        for user in users:
            Notification.objects.create(
                user=user,
                title=title,
                content=content,
                notification_type='system'
            )
        
        messages.success(request, f'已向 {users.count()} 位用户发送通知')
        return redirect('admin_panel:notification_history')
    
    courses = Course.objects.all()
    context = {
        'courses': courses,
    }
    return render(request, 'admin_panel/notification_bulk.html', context)


# ==================== 八、教师评价与反馈管理 ====================

@login_required
@admin_required
def feedback_management(request):
    """评价管理"""
    feedbacks = Feedback.objects.select_related('submitter', 'teacher', 'course').order_by('-created_at')

    role_filter = request.GET.get('role', '')
    teacher_filter = request.GET.get('teacher', '')
    course_filter = request.GET.get('course', '')

    if role_filter:
        feedbacks = feedbacks.filter(submitter_role=role_filter)
    if teacher_filter:
        feedbacks = feedbacks.filter(teacher_id=teacher_filter)
    if course_filter:
        feedbacks = feedbacks.filter(course_id=course_filter)

    paginator = Paginator(feedbacks, 20)
    page = request.GET.get('page', 1)
    feedback_page = paginator.get_page(page)

    context = {
        'feedbacks': feedback_page,
        'role_filter': role_filter,
        'teacher_filter': teacher_filter,
        'course_filter': course_filter,
        'teachers': User.objects.filter(role='teacher').order_by('username'),
        'courses': Course.objects.all().order_by('title'),
        'role_choices': Feedback.ROLE_CHOICES,
    }
    return render(request, 'admin_panel/feedback_management.html', context)


@login_required
@admin_required
def delete_feedback(request, pk):
    """删除评价"""
    feedback = get_object_or_404(Feedback, pk=pk)
    if request.method == 'POST':
        feedback.delete()
        messages.success(request, '评价已删除')
    else:
        messages.error(request, '请使用删除按钮删除评价')
    return redirect('admin_panel:feedback_management')


@login_required
@admin_required
def feedback_statistics(request):
    """评价统计"""
    context = {
        'message': '评价统计功能待实现',
    }
    return render(request, 'admin_panel/feedback_statistics.html', context)


@login_required
@admin_required
def teacher_evaluation(request):
    """教师绩效考核"""
    context = {
        'message': '教师绩效考核功能待实现',
    }
    return render(request, 'admin_panel/teacher_evaluation.html', context)

