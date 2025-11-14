from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from django.db.models import Sum, Count, Avg, Case, When, IntegerField
from django.db.models.functions import TruncDate, TruncMonth, TruncQuarter, TruncYear
from payments.models import Invoice
from courses.models import Course, Enrollment
from assignments.models import Assignment, Submission, Grade
from django.http import HttpResponse
import csv

User = get_user_model()

def is_staff_or_teacher(user):
    return user.is_staff or user.role == 'teacher'


@login_required
@user_passes_test(lambda u: u.is_staff)
def dashboard(request):
    """数据分析仪表盘"""
    return render(request, 'analytics/dashboard.html')



@login_required
@user_passes_test(lambda u: u.is_staff)
def finance_report(request):
    """财务统计：营收趋势、按课程/教师/支付方式聚合"""
    qs = Invoice.objects.filter(status__in=['paid', 'refunded'])

    # 过滤条件
    start = request.GET.get('start')
    end = request.GET.get('end')
    course_id = request.GET.get('course')
    teacher_id = request.GET.get('teacher')

    if start:
        qs = qs.filter(created_at__date__gte=start)
    if end:
        qs = qs.filter(created_at__date__lte=end)
    if course_id:
        qs = qs.filter(course_id=course_id)
    if teacher_id:
        qs = qs.filter(course__teacher_id=teacher_id)

    # 合计与按周期
    total_amount = qs.filter(status='paid').aggregate(total=Sum('amount'))['total'] or 0
    period = request.GET.get('period', 'day')  # day|month|quarter|year
    if period == 'month':
        agg_qs = qs.filter(status='paid').annotate(p=TruncMonth('created_at')).values('p').annotate(amount=Sum('amount')).order_by('p')
    elif period == 'quarter':
        agg_qs = qs.filter(status='paid').annotate(p=TruncQuarter('created_at')).values('p').annotate(amount=Sum('amount')).order_by('p')
    elif period == 'year':
        agg_qs = qs.filter(status='paid').annotate(p=TruncYear('created_at')).values('p').annotate(amount=Sum('amount')).order_by('p')
    else:
        agg_qs = qs.filter(status='paid').annotate(p=TruncDate('created_at')).values('p').annotate(amount=Sum('amount')).order_by('p')
    daily_labels = [str(x['p']) for x in agg_qs]
    daily_values = [float(x['amount']) for x in agg_qs]

    # 按课程/教师/网关
    by_course = qs.filter(status='paid').values('course_id', 'course__title').annotate(amount=Sum('amount'), cnt=Count('id')).order_by('-amount')[:20]
    by_teacher = qs.filter(status='paid').values('course__teacher_id', 'course__teacher__username').annotate(amount=Sum('amount'), cnt=Count('id')).order_by('-amount')[:20]
    by_gateway = qs.filter(status='paid').values('gateway').annotate(amount=Sum('amount'), cnt=Count('id')).order_by('-amount')

    context = {
        'total_amount': total_amount,
        'daily_labels': daily_labels,
        'daily_values': daily_values,
        'by_course': by_course,
        'by_teacher': by_teacher,
        'by_gateway': by_gateway,
        'start': start or '',
        'end': end or '',
        'course_id': course_id or '',
        'teacher_id': teacher_id or '',
        'period': period,
    }
    return render(request, 'analytics/finance_report.html', context)


@login_required
@user_passes_test(lambda u: u.is_staff)
def export_invoices_csv(request):
    """导出订单CSV：支持起止日期/课程/教师过滤"""
    qs = Invoice.objects.all()
    start = request.GET.get('start')
    end = request.GET.get('end')
    course_id = request.GET.get('course')
    teacher_id = request.GET.get('teacher')

    if start:
        qs = qs.filter(created_at__date__gte=start)
    if end:
        qs = qs.filter(created_at__date__lte=end)
    if course_id:
        qs = qs.filter(course_id=course_id)
    if teacher_id:
        qs = qs.filter(course__teacher_id=teacher_id)

    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="invoices.csv"'
    writer = csv.writer(response)
    writer.writerow(['订单ID', '学生', '课程', '金额', '状态', '网关', '商户单号', '创建时间', '支付时间'])
    for inv in qs.select_related('student', 'course'):
        writer.writerow([
            inv.id,
            inv.student.username,
            inv.course.title,
            inv.amount,
            inv.get_status_display(),
            inv.gateway or '',
            inv.out_trade_no or '',
            inv.created_at,
            inv.paid_at or '',
        ])
    return response


@login_required
@user_passes_test(lambda u: u.is_staff)
def export_invoices_xlsx(request):
    """导出订单Excel（xlsx），多表：已支付、已退款、已关闭"""
    from openpyxl import Workbook

    def filter_qs():
        qs = Invoice.objects.all()
        start = request.GET.get('start')
        end = request.GET.get('end')
        course_id = request.GET.get('course')
        teacher_id = request.GET.get('teacher')
        if start:
            qs = qs.filter(created_at__date__gte=start)
        if end:
            qs = qs.filter(created_at__date__lte=end)
        if course_id:
            qs = qs.filter(course_id=course_id)
        if teacher_id:
            qs = qs.filter(course__teacher_id=teacher_id)
        return qs.select_related('student', 'course')

    wb = Workbook()
    sheets = [
        ('已支付', filter_qs().filter(status='paid')),
        ('已退款', filter_qs().filter(status='refunded')),
        ('已关闭', filter_qs().filter(status='closed')),
    ]

    for idx, (title, qs) in enumerate(sheets):
        ws = wb.active if idx == 0 else wb.create_sheet()
        ws.title = title
        ws.append(['订单ID', '学生', '课程', '金额', '状态', '网关', '商户单号', '创建时间', '支付时间', '过期时间', '关闭时间'])
        for inv in qs:
            ws.append([
                inv.id,
                inv.student.username,
                inv.course.title,
                float(inv.amount),
                inv.get_status_display(),
                inv.gateway or '',
                inv.out_trade_no or '',
                inv.created_at,
                inv.paid_at or '',
                inv.expires_at or '',
                inv.closed_at or '',
            ])

    from io import BytesIO
    bio = BytesIO()
    wb.save(bio)
    bio.seek(0)
    resp = HttpResponse(bio.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    resp['Content-Disposition'] = 'attachment; filename="invoices.xlsx"'
    return resp


@login_required
@user_passes_test(is_staff_or_teacher)
def grade_statistics(request):
    """成绩统计与分析"""
    from .forms import GradeStatisticsFilterForm
    
    form = GradeStatisticsFilterForm(request.GET or None)
    
    # 基础查询
    grades_query = Grade.objects.select_related(
        'submission__assignment__course',
        'submission__assignment__teacher',
        'submission__student'
    )
    
    # 应用筛选
    course_filter = None
    teacher_filter = None
    grade_level_filter = None
    
    if form.is_valid():
        if form.cleaned_data.get('course'):
            course_filter = form.cleaned_data['course']
            grades_query = grades_query.filter(submission__assignment__course=course_filter)
        
        if form.cleaned_data.get('teacher'):
            teacher_filter = form.cleaned_data['teacher']
            grades_query = grades_query.filter(submission__assignment__teacher=teacher_filter)
        
        if form.cleaned_data.get('grade_level'):
            grade_level_filter = form.cleaned_data['grade_level']
            grades_query = grades_query.filter(submission__assignment__course__grade_level=grade_level_filter)
    
    # 如果是教师，只看自己的数据
    if request.user.role == 'teacher':
        grades_query = grades_query.filter(submission__assignment__teacher=request.user)
    
    # 总体统计
    total_grades = grades_query.count()
    avg_score = grades_query.aggregate(avg=Avg('score'))['avg'] or 0
    
    # 优秀率（>=90分）
    excellent_count = grades_query.filter(score__gte=90).count()
    excellent_rate = (excellent_count / total_grades * 100) if total_grades > 0 else 0
    
    # 通过率（>=60分）
    pass_count = grades_query.filter(score__gte=60).count()
    pass_rate = (pass_count / total_grades * 100) if total_grades > 0 else 0
    
    # 按课程统计
    course_stats = grades_query.values(
        'submission__assignment__course__title',
        'submission__assignment__course__id'
    ).annotate(
        avg_score=Avg('score'),
        total_students=Count('submission__student', distinct=True),
        total_grades=Count('id'),
        pass_count=Count(Case(When(score__gte=60, then=1), output_field=IntegerField())),
        excellent_count=Count(Case(When(score__gte=90, then=1), output_field=IntegerField()))
    ).order_by('-avg_score')
    
    # 计算通过率和优秀率
    for stat in course_stats:
        stat['pass_rate'] = (stat['pass_count'] / stat['total_grades'] * 100) if stat['total_grades'] > 0 else 0
        stat['excellent_rate'] = (stat['excellent_count'] / stat['total_grades'] * 100) if stat['total_grades'] > 0 else 0
    
    # 按教师统计
    teacher_stats = grades_query.values(
        'submission__assignment__teacher__username',
        'submission__assignment__teacher__id'
    ).annotate(
        avg_score=Avg('score'),
        total_assignments=Count('submission__assignment', distinct=True),
        total_grades=Count('id'),
        pass_count=Count(Case(When(score__gte=60, then=1), output_field=IntegerField()))
    ).order_by('-avg_score')
    
    for stat in teacher_stats:
        stat['pass_rate'] = (stat['pass_count'] / stat['total_grades'] * 100) if stat['total_grades'] > 0 else 0
    
    # 作业完成率统计
    if course_filter:
        # 特定课程的作业完成率
        total_students = Enrollment.objects.filter(
            course=course_filter,
            status__in=['paid', 'completed']
        ).count()
        total_assignments = Assignment.objects.filter(course=course_filter).count()
        total_submissions = Submission.objects.filter(
            assignment__course=course_filter
        ).count()
        expected_submissions = total_students * total_assignments
        completion_rate = (total_submissions / expected_submissions * 100) if expected_submissions > 0 else 0
    else:
        # 全局作业完成率
        total_expected = 0
        total_actual = 0
        for course in Course.objects.filter(is_active=True):
            students = Enrollment.objects.filter(
                course=course,
                status__in=['paid', 'completed']
            ).count()
            assignments = Assignment.objects.filter(course=course).count()
            submissions = Submission.objects.filter(assignment__course=course).count()
            total_expected += students * assignments
            total_actual += submissions
        completion_rate = (total_actual / total_expected * 100) if total_expected > 0 else 0
    
    context = {
        'form': form,
        'total_grades': total_grades,
        'avg_score': round(avg_score, 1),
        'excellent_rate': round(excellent_rate, 1),
        'pass_rate': round(pass_rate, 1),
        'completion_rate': round(completion_rate, 1),
        'course_stats': course_stats,
        'teacher_stats': teacher_stats,
        'course_filter': course_filter,
        'teacher_filter': teacher_filter,
        'grade_level_filter': grade_level_filter,
    }
    return render(request, 'analytics/grade_statistics.html', context)

