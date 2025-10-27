from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Notification


@login_required
def notification_list(request):
    """通知列表"""
    notifications = Notification.objects.filter(user=request.user)[:20]
    
    # 标记为已读
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    
    return render(request, 'notifications/list.html', {'notifications': notifications})


