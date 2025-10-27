from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from django.db.models import Sum, Count
from django.db.models.functions import TruncDate, TruncMonth, TruncQuarter, TruncYear
from payments.models import Invoice
from django.http import HttpResponse
import csv

User = get_user_model()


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

