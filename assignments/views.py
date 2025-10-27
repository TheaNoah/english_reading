from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Assignment, Submission, Grade


@login_required
def assignment_list(request):
    """作业列表"""
    if request.user.role == 'student':
        assignments = Assignment.objects.filter(course__enrollments__student=request.user)
    elif request.user.role == 'teacher':
        assignments = Assignment.objects.filter(teacher=request.user)
    else:
        assignments = Assignment.objects.all()
    
    return render(request, 'assignments/list.html', {'assignments': assignments})


@login_required
def assignment_detail(request, pk):
    """作业详情"""
    assignment = get_object_or_404(Assignment, pk=pk)
    
    # 获取学生提交记录
    submission = None
    grade = None
    if request.user.role == 'student':
        submission = Submission.objects.filter(
            assignment=assignment,
            student=request.user
        ).first()
        if submission:
            grade = Grade.objects.filter(submission=submission).first()
    
    context = {
        'assignment': assignment,
        'submission': submission,
        'grade': grade,
    }
    return render(request, 'assignments/detail.html', context)
