from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Invoice, CallbackLog, Transaction
from courses.models import Enrollment
from django.http import JsonResponse


@login_required
def invoice_list(request):
    """订单列表：学生仅看本人；家长仅看名下孩子；其他角色看全部"""
    if request.user.role == 'student':
        invoices = Invoice.objects.filter(student=request.user)
    elif request.user.role == 'parent':
        from accounts.models import ParentStudentRelation
        child_ids = ParentStudentRelation.objects.filter(parent=request.user).values_list('student_id', flat=True)
        invoices = Invoice.objects.filter(student_id__in=list(child_ids))
    else:
        invoices = Invoice.objects.all()
    
    return render(request, 'payments/invoice_list.html', {'invoices': invoices})


@login_required
def invoice_detail(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    # 权限：学生本人或家长(名下孩子)或其他有权限角色
    if request.user.role == 'student' and invoice.student_id != request.user.id:
        messages.error(request, '无权查看该订单')
        return redirect('payments:invoice_list')
    if request.user.role == 'parent':
        from accounts.models import ParentStudentRelation
        child_ids = ParentStudentRelation.objects.filter(parent=request.user).values_list('student_id', flat=True)
        if invoice.student_id not in child_ids:
            messages.error(request, '无权查看该订单')
            return redirect('payments:invoice_list')
    return render(request, 'payments/invoice_detail.html', { 'invoice': invoice })


@login_required
def pay_invoice(request, invoice_id):
    """模拟支付：将订单标记为已支付，并更新报名状态"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    # 仅学生本人可支付
    if request.user.role != 'student' or invoice.student_id != request.user.id:
        messages.error(request, '无权操作该订单')
        return redirect('payments:invoice_list')

    if invoice.status == 'paid':
        messages.info(request, '该订单已支付')
        return redirect('payments:invoice_list')

    # 标记支付成功
    invoice.status = 'paid'
    invoice.paid_at = timezone.now()
    invoice.save(update_fields=['status', 'paid_at'])

    # 更新报名状态
    enrollment, _ = Enrollment.objects.get_or_create(
        student=request.user,
        course=invoice.course,
        defaults={'status': 'paid'}
    )
    if enrollment.status != 'paid':
        enrollment.status = 'paid'
        enrollment.save(update_fields=['status'])

    # 更新课程当前人数（防止重复计数）
    course = invoice.course
    if not course.enrollments.filter(status__in=['paid', 'completed']).count() == course.current_students:
        course.current_students = course.enrollments.filter(status__in=['paid', 'completed']).count()
        course.save(update_fields=['current_students'])

    messages.success(request, '支付成功，报名已生效')
    return redirect('payments:invoice_list')


@login_required
def create_trade(request, invoice_id):
    """创建支付交易（生成商户订单号和选择网关）占位接口"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    if request.user.role != 'student' or invoice.student_id != request.user.id:
        messages.error(request, '无权操作该订单')
        return redirect('payments:invoice_list')

    if invoice.status != 'pending':
        messages.info(request, '订单非待支付状态，无需下单')
        return redirect('payments:invoice_list')

    gateway = request.GET.get('gateway') or request.POST.get('gateway') or 'alipay'
    # 生成商户订单号（示例：INV-<id>-<timestamp>）
    if not invoice.out_trade_no:
        invoice.out_trade_no = f"INV-{invoice.id}-{int(timezone.now().timestamp())}"
    invoice.gateway = gateway
    invoice.save(update_fields=['out_trade_no', 'gateway'])

    # 构造支付链接（示例占位：根据不同网关生成扫码URL）
    if gateway == 'wechat':
        payment_url = f"https://pay.example.com/wechat/qr?out_trade_no={invoice.out_trade_no}&amount={invoice.amount}"
    else:
        payment_url = f"https://pay.example.com/alipay/qr?out_trade_no={invoice.out_trade_no}&amount={invoice.amount}"

    # 保存到数据库并设置过期时间（30分钟）
    if not invoice.expires_at:
        invoice.expires_at = timezone.now() + timezone.timedelta(minutes=30)
    invoice.payment_url = payment_url
    invoice.save(update_fields=['payment_url', 'expires_at', 'gateway', 'out_trade_no'])
    return redirect('payments:pay_page', invoice_id=invoice.id)
@login_required
def pay_page(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    if request.user.role == 'student' and invoice.student_id != request.user.id:
        messages.error(request, '无权查看该订单')
        return redirect('payments:invoice_list')
    # 取出创建交易时存的支付链接（演示用）。真实项目中应存入数据库或重新生成。
    return render(request, 'payments/pay_page.html', { 'invoice': invoice, 'payment_url': invoice.payment_url })


@login_required
def invoice_status(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    # 权限检查（同上略）
    return JsonResponse({ 'status': invoice.status })


@login_required
def transaction_detail(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    tx = getattr(invoice, 'transaction', None)
    return render(request, 'payments/transaction_detail.html', { 'invoice': invoice, 'tx': tx })


@login_required
def callback_list(request):
    logs = CallbackLog.objects.order_by('-created_at')[:200]
    return render(request, 'payments/callback_list.html', { 'logs': logs })


@login_required
def callback_detail(request, log_id):
    log = get_object_or_404(CallbackLog, id=log_id)
    return render(request, 'payments/callback_detail.html', { 'log': log })


from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
def alipay_notify(request):
    """支付宝异步通知占位：验签->查单->幂等更新支付状态"""
    # 实际需读取 request.body、获取签名参数并验签，这里为占位
    out_trade_no = request.POST.get('out_trade_no')
    trade_status = request.POST.get('trade_status')  # TRADE_SUCCESS 等
    # 记录日志（占位）
    CallbackLog.objects.create(
        gateway='alipay',
        out_trade_no=out_trade_no or '',
        payload=request.body.decode('utf-8', errors='ignore'),
        is_valid=True,
        processed=False,
    )
    if not out_trade_no:
        return render(request, 'payments/notify_result.html', { 'ok': False, 'message': '缺少out_trade_no' })

    invoice = get_object_or_404(Invoice, out_trade_no=out_trade_no)
    if trade_status in ['TRADE_SUCCESS', 'TRADE_FINISHED']:
        # 幂等支付处理
        if invoice.status != 'paid':
            invoice.status = 'paid'
            invoice.paid_at = timezone.now()
            invoice.save(update_fields=['status', 'paid_at'])

            enrollment, _ = Enrollment.objects.get_or_create(
                student=invoice.student,
                course=invoice.course,
                defaults={'status': 'paid'}
            )
            if enrollment.status != 'paid':
                enrollment.status = 'paid'
                enrollment.save(update_fields=['status'])

            course = invoice.course
            paid_count = course.enrollments.filter(status__in=['paid', 'completed']).count()
            if course.current_students != paid_count:
                course.current_students = paid_count
                course.save(update_fields=['current_students'])
    # 标记日志为处理完成
    CallbackLog.objects.filter(gateway='alipay', out_trade_no=out_trade_no).update(processed=True, is_valid=True)
    return render(request, 'payments/notify_result.html', { 'ok': True })


@csrf_exempt
def wechat_notify(request):
    """微信支付异步通知占位：验签->查单->幂等更新支付状态"""
    out_trade_no = request.POST.get('out_trade_no')
    trade_state = request.POST.get('trade_state')  # SUCCESS 等
    CallbackLog.objects.create(
        gateway='wechat',
        out_trade_no=out_trade_no or '',
        payload=request.body.decode('utf-8', errors='ignore'),
        is_valid=True,
        processed=False,
    )
    if not out_trade_no:
        return render(request, 'payments/notify_result.html', { 'ok': False, 'message': '缺少out_trade_no' })

    invoice = get_object_or_404(Invoice, out_trade_no=out_trade_no)
    if trade_state in ['SUCCESS']:
        if invoice.status != 'paid':
            invoice.status = 'paid'
            invoice.paid_at = timezone.now()
            invoice.save(update_fields=['status', 'paid_at'])

            enrollment, _ = Enrollment.objects.get_or_create(
                student=invoice.student,
                course=invoice.course,
                defaults={'status': 'paid'}
            )
            if enrollment.status != 'paid':
                enrollment.status = 'paid'
                enrollment.save(update_fields=['status'])

            course = invoice.course
            paid_count = course.enrollments.filter(status__in=['paid', 'completed']).count()
            if course.current_students != paid_count:
                course.current_students = paid_count
                course.save(update_fields=['current_students'])
    CallbackLog.objects.filter(gateway='wechat', out_trade_no=out_trade_no).update(processed=True, is_valid=True)
    return render(request, 'payments/notify_result.html', { 'ok': True })

@login_required
def cancel_invoice(request, invoice_id):
    """取消待支付订单，并同步报名状态/课程人数"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    if request.user.role != 'student' or invoice.student_id != request.user.id:
        messages.error(request, '无权操作该订单')
        return redirect('payments:invoice_list')

    if invoice.status != 'pending':
        messages.info(request, '仅待支付订单可取消')
        return redirect('payments:invoice_list')

    invoice.status = 'cancelled'
    invoice.save(update_fields=['status'])

    # 取消报名（若存在待付款报名记录）
    try:
        enrollment = Enrollment.objects.get(student_id=invoice.student_id, course_id=invoice.course_id)
        if enrollment.status == 'pending':
            enrollment.status = 'cancelled'
            enrollment.save(update_fields=['status'])
    except Enrollment.DoesNotExist:
        pass

    messages.success(request, '订单已取消')
    return redirect('payments:invoice_list')


@login_required
def refund_invoice(request, invoice_id):
    """退款已支付订单，并同步报名状态/课程人数"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    if request.user.role != 'student' or invoice.student_id != request.user.id:
        messages.error(request, '无权操作该订单')
        return redirect('payments:invoice_list')

    if invoice.status != 'paid':
        messages.info(request, '仅已支付订单可申请退款')
        return redirect('payments:invoice_list')

    invoice.status = 'refunded'
    invoice.save(update_fields=['status'])

    # 报名置为取消，并回退课程当前人数
    try:
        enrollment = Enrollment.objects.get(student_id=invoice.student_id, course_id=invoice.course_id)
        if enrollment.status in ['paid', 'completed']:
            enrollment.status = 'cancelled'
            enrollment.save(update_fields=['status'])
    except Enrollment.DoesNotExist:
        pass

    course = invoice.course
    paid_count = course.enrollments.filter(status__in=['paid', 'completed']).count()
    if course.current_students != paid_count:
        course.current_students = paid_count
        course.save(update_fields=['current_students'])

    messages.success(request, '订单已退款')
    return redirect('payments:invoice_list')

