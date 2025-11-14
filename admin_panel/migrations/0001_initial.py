from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('courses', '0002_course_course_code'),
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Feedback',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('submitter_role', models.CharField(choices=[('student', '学生'), ('parent', '家长')], default='student', max_length=20, verbose_name='提交角色')),
                ('rating', models.PositiveSmallIntegerField(blank=True, help_text='可选值 1-5，数字越高表示越满意', null=True, verbose_name='评分')),
                ('content', models.TextField(verbose_name='反馈内容')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='评价时间')),
                ('course', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='feedbacks', to='courses.course', verbose_name='课程')),
                ('submitter', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='submitted_feedbacks', to='accounts.user', verbose_name='提交用户')),
                ('teacher', models.ForeignKey(blank=True, limit_choices_to={'role': 'teacher'}, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='received_feedbacks', to='accounts.user', verbose_name='教师')),
            ],
            options={
                'verbose_name': '教师评价',
                'verbose_name_plural': '教师评价',
                'db_table': 'teacher_feedbacks',
                'ordering': ['-created_at'],
            },
        ),
    ]

