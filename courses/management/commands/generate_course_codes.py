"""
为现有课程生成课程编号
"""
from django.core.management.base import BaseCommand
from courses.models import Course


class Command(BaseCommand):
    help = '为所有没有 course_code 的课程生成编号'

    def handle(self, *args, **options):
        courses = Course.objects.filter(course_code__isnull=True) | Course.objects.filter(course_code='')
        count = 0
        for course in courses:
            # 生成格式：COURSE-{ID}
            course.course_code = f'COURSE-{course.id:04d}'
            course.save(update_fields=['course_code'])
            count += 1
            self.stdout.write(f'已为课程 {course.title} (ID: {course.id}) 生成编号: {course.course_code}')
        
        self.stdout.write(self.style.SUCCESS(f'共为 {count} 个课程生成了编号'))






