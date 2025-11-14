from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Q, Avg
from .models import Assignment, Submission, Grade
from .forms import AssignmentForm, SubmissionForm, GradeForm
from courses.models import Enrollment
from accounts.models import ParentStudentRelation


@login_required
def assignment_list(request):
    """作业列表"""
    if request.user.role == 'student':
        # 学生看到已报名课程的作业
        assignments = Assignment.objects.filter(
            course__enrollments__student=request.user,
            course__enrollments__status__in=['paid', 'completed']
        ).select_related('course', 'teacher').order_by('-due_date')
        
        # 附带提交状态
        for assignment in assignments:
            assignment.my_submission = Submission.objects.filter(
                assignment=assignment,
                student=request.user
            ).first()
    elif request.user.role == 'teacher':
        assignments = Assignment.objects.filter(
            teacher=request.user
        ).select_related('course').annotate(
            submission_count=Count('submissions')
        ).order_by('-created_at')
    elif request.user.role == 'parent':
        # 家长看到孩子们的所有作业
        child_ids = ParentStudentRelation.objects.filter(
            parent=request.user
        ).values_list('student_id', flat=True)
        assignments = Assignment.objects.filter(
            course__enrollments__student_id__in=child_ids,
            course__enrollments__status__in=['paid', 'completed']
        ).select_related('course', 'teacher').distinct().order_by('-due_date')
    else:
        assignments = Assignment.objects.all().select_related('course', 'teacher').order_by('-created_at')
    
    return render(request, 'assignments/list.html', {'assignments': assignments})


@login_required
def assignment_detail(request, pk):
    """作业详情"""
    assignment = get_object_or_404(Assignment, pk=pk)
    
    # 权限检查
    can_view = False
    can_submit = False
    can_grade = False
    
    if request.user.role == 'teacher' and assignment.teacher == request.user:
        can_view = True
        can_grade = True
    elif request.user.role == 'student':
        # 检查是否已报名该课程
        is_enrolled = Enrollment.objects.filter(
            student=request.user,
            course=assignment.course,
            status__in=['paid', 'completed']
        ).exists()
        if is_enrolled:
            can_view = True
            can_submit = True
    elif request.user.role == 'parent':
        # 检查是否为孩子的作业
        child_ids = ParentStudentRelation.objects.filter(
            parent=request.user
        ).values_list('student_id', flat=True)
        is_child_assignment = Enrollment.objects.filter(
            student_id__in=child_ids,
            course=assignment.course,
            status__in=['paid', 'completed']
        ).exists()
        can_view = is_child_assignment
    elif request.user.is_staff:
        can_view = True
    
    if not can_view:
        messages.error(request, '您没有权限查看该作业')
        return redirect('assignments:list')
    
    # 获取学生提交记录
    submission = None
    grade = None
    if request.user.role == 'student':
        submission = Submission.objects.filter(
            assignment=assignment,
            student=request.user
        ).first()
        if submission:
            grade = getattr(submission, 'grade', None)
    elif request.user.role == 'parent':
        # 家长可以查看孩子的提交与成绩
        child_ids = ParentStudentRelation.objects.filter(
            parent=request.user
        ).values_list('student_id', flat=True)
        submissions_with_grades = Submission.objects.filter(
            assignment=assignment,
            student_id__in=child_ids
        ).select_related('student')
        context['child_submissions'] = []
        for sub in submissions_with_grades:
            context['child_submissions'].append({
                'student': sub.student,
                'submission': sub,
                'grade': getattr(sub, 'grade', None)
            })
    
    # 教师查看所有提交
    submissions = None
    if request.user.role == 'teacher' and assignment.teacher == request.user:
        submissions = Submission.objects.filter(
            assignment=assignment
        ).select_related('student').order_by('-submitted_at')
        for sub in submissions:
            sub.grade_obj = getattr(sub, 'grade', None)
    
    context = {
        'assignment': assignment,
        'submission': submission,
        'grade': grade,
        'can_submit': can_submit,
        'can_grade': can_grade,
        'submissions': submissions,
    }
    return render(request, 'assignments/detail.html', context)


@login_required
def assignment_create(request):
    """教师布置作业"""
    if request.user.role != 'teacher':
        messages.error(request, '只有教师可以布置作业')
        return redirect('assignments:list')
    
    if request.method == 'POST':
        form = AssignmentForm(request.POST, user=request.user)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.teacher = request.user
            assignment.save()
            messages.success(request, '作业布置成功')
            return redirect('assignments:detail', pk=assignment.id)
    else:
        form = AssignmentForm(user=request.user)
    
    return render(request, 'assignments/create.html', {'form': form})


@login_required
def assignment_edit(request, pk):
    """教师编辑作业"""
    assignment = get_object_or_404(Assignment, pk=pk, teacher=request.user)
    
    if request.method == 'POST':
        form = AssignmentForm(request.POST, instance=assignment, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, '作业更新成功')
            return redirect('assignments:detail', pk=assignment.id)
    else:
        form = AssignmentForm(instance=assignment, user=request.user)
    
    return render(request, 'assignments/create.html', {'form': form, 'assignment': assignment})


@login_required
def assignment_delete(request, pk):
    """教师删除作业"""
    assignment = get_object_or_404(Assignment, pk=pk, teacher=request.user)
    
    if request.method == 'POST':
        assignment.delete()
        messages.success(request, '作业已删除')
        return redirect('assignments:list')
    
    return render(request, 'assignments/delete.html', {'assignment': assignment})


@login_required
def submit_assignment(request, pk):
    """学生提交作业"""
    assignment = get_object_or_404(Assignment, pk=pk)
    
    # 检查权限
    is_enrolled = Enrollment.objects.filter(
        student=request.user,
        course=assignment.course,
        status__in=['paid', 'completed']
    ).exists()
    
    if not is_enrolled or request.user.role != 'student':
        messages.error(request, '您没有权限提交该作业')
        return redirect('assignments:detail', pk=pk)
    
    # 检查是否已提交
    existing = Submission.objects.filter(
        assignment=assignment,
        student=request.user
    ).first()
    
    if request.method == 'POST':
        form = SubmissionForm(request.POST, request.FILES, instance=existing)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.assignment = assignment
            submission.student = request.user
            submission.status = 'submitted'
            submission.save()
            messages.success(request, '作业提交成功')
            return redirect('assignments:detail', pk=pk)
    else:
        form = SubmissionForm(instance=existing)
    
    return render(request, 'assignments/submit.html', {
        'form': form,
        'assignment': assignment,
        'existing': existing
    })


@login_required
def grade_submission(request, submission_id):
    """教师批改作业"""
    submission = get_object_or_404(Submission, pk=submission_id)
    assignment = submission.assignment
    
    if request.user.role != 'teacher' or assignment.teacher != request.user:
        messages.error(request, '您没有权限批改该作业')
        return redirect('assignments:list')
    
    # 获取或创建成绩记录
    grade = getattr(submission, 'grade', None)
    
    if request.method == 'POST':
        form = GradeForm(request.POST, instance=grade, max_score=assignment.total_points)
        if form.is_valid():
            grade_obj = form.save(commit=False)
            grade_obj.submission = submission
            grade_obj.graded_by = request.user
            grade_obj.save()
            
            # 更新提交状态
            submission.status = 'graded'
            submission.graded_at = timezone.now()
            submission.save()
            
            messages.success(request, f'已为 {submission.student.username} 评分')
            return redirect('assignments:detail', pk=assignment.id)
    else:
        form = GradeForm(instance=grade, max_score=assignment.total_points)
    
    return render(request, 'assignments/grade.html', {
        'form': form,
        'submission': submission,
        'assignment': assignment
    })


@login_required
def learning_progress(request):
    """学习进度查看（家长/学生）"""
    if request.user.role == 'parent':
        # 家长查看所有孩子的进度
        child_ids = ParentStudentRelation.objects.filter(
            parent=request.user
        ).values_list('student_id', flat=True)
        
        from accounts.models import User
        children = User.objects.filter(id__in=child_ids)
        
        progress_data = []
        for child in children:
            # 统计该孩子的作业情况
            total_assignments = Assignment.objects.filter(
                course__enrollments__student=child,
                course__enrollments__status__in=['paid', 'completed']
            ).count()
            
            submitted = Submission.objects.filter(student=child).count()
            graded = Submission.objects.filter(student=child, status='graded').count()
            
            avg_score = Grade.objects.filter(
                submission__student=child
            ).aggregate(avg=Avg('score'))['avg'] or 0
            
            progress_data.append({
                'student': child,
                'total_assignments': total_assignments,
                'submitted': submitted,
                'graded': graded,
                'avg_score': round(avg_score, 1),
                'completion_rate': round(submitted / total_assignments * 100, 1) if total_assignments > 0 else 0
            })
        
        return render(request, 'assignments/progress.html', {
            'progress_data': progress_data,
            'is_parent': True
        })
    
    elif request.user.role == 'student':
        # 学生查看自己的进度
        total_assignments = Assignment.objects.filter(
            course__enrollments__student=request.user,
            course__enrollments__status__in=['paid', 'completed']
        ).count()
        
        submissions = Submission.objects.filter(
            student=request.user
        ).select_related('assignment', 'assignment__course')
        
        submitted = submissions.count()
        graded = submissions.filter(status='graded').count()
        
        avg_score = Grade.objects.filter(
            submission__student=request.user
        ).aggregate(avg=Avg('score'))['avg'] or 0
        
        # 按课程分组
        recent_submissions = submissions.order_by('-submitted_at')[:10]
        for sub in recent_submissions:
            sub.grade_obj = getattr(sub, 'grade', None)
        
        return render(request, 'assignments/progress.html', {
            'total_assignments': total_assignments,
            'submitted': submitted,
            'graded': graded,
            'avg_score': round(avg_score, 1),
            'completion_rate': round(submitted / total_assignments * 100, 1) if total_assignments > 0 else 0,
            'recent_submissions': recent_submissions,
            'is_parent': False
        })
    
    else:
        messages.error(request, '该功能仅供学生和家长使用')
        return redirect('accounts:home')
