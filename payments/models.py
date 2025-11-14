"""
支付管理模型
"""
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Invoice(models.Model):
    """订单"""
    STATUS_CHOICES = [
        ('pending', '待支付'),
        ('paid', '已支付'),
        ('cancelled', '已取消'),
        ('refunded', '已退款'),
        ('closed', '已关闭'),
    ]
    
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='invoices',
        verbose_name='学生'
    )
    buyer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='purchased_invoices',
        verbose_name='购买人',
        help_text='实际支付的用户（通常是家长）'
    )
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.CASCADE,
        related_name='invoices',
        verbose_name='课程'
    )
    amount = models.DecimalField('金额', max_digits=10, decimal_places=2)
    out_trade_no = models.CharField('商户订单号', max_length=64, unique=True, blank=True, null=True)
    gateway = models.CharField('支付网关', max_length=20, choices=[('alipay', '支付宝'), ('wechat', '微信')], blank=True, null=True)
    payment_url = models.URLField('支付链接', blank=True, null=True)
    expires_at = models.DateTimeField('过期时间', blank=True, null=True)
    closed_at = models.DateTimeField('关闭时间', blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    paid_at = models.DateTimeField('支付时间', blank=True, null=True)
    
    class Meta:
        db_table = 'invoices'
        verbose_name = '订单'
        verbose_name_plural = '订单'
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['status', '-created_at']),
        ]
    
    def __str__(self):
        return f"订单 {self.id} - {self.student.username}"


class Transaction(models.Model):
    """交易记录"""
    PAYMENT_METHODS = [
        ('alipay', '支付宝'),
        ('wechat', '微信支付'),
        ('bank', '银行卡'),
        ('other', '其他'),
    ]
    
    invoice = models.OneToOneField(
        Invoice,
        on_delete=models.CASCADE,
        related_name='transaction',
        verbose_name='订单'
    )
    payment_method = models.CharField('支付方式', max_length=20, choices=PAYMENT_METHODS)
    transaction_id = models.CharField('交易号', max_length=100, blank=True, null=True)
    created_at = models.DateTimeField('交易时间', auto_now_add=True)
    
    class Meta:
        db_table = 'transactions'
        verbose_name = '交易记录'
        verbose_name_plural = '交易记录'
    
    def __str__(self):
        return f"交易 {self.transaction_id}"



class CallbackLog(models.Model):
    """支付回调日志（记录原始报文与处理结果）"""
    gateway = models.CharField('支付网关', max_length=20)
    out_trade_no = models.CharField('商户订单号', max_length=64)
    payload = models.TextField('原始报文')
    is_valid = models.BooleanField('验签是否通过', default=False)
    processed = models.BooleanField('是否已处理', default=False)
    created_at = models.DateTimeField('回调时间', auto_now_add=True)

    class Meta:
        db_table = 'callback_logs'
        verbose_name = '支付回调日志'
        verbose_name_plural = '支付回调日志'

    def __str__(self):
        return f"{self.gateway}:{self.out_trade_no}"

