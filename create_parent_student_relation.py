"""
创建家长-学生关联的示例脚本
使用方法: python manage.py shell
然后复制粘贴下面的代码
"""

from accounts.models import User, ParentStudentRelation, StudentProfile

# 示例：创建家长和学生并建立关联

print("=" * 50)
print("创建家长-学生关联示例")
print("=" * 50)

# 1. 创建家长账号
try:
    parent = User.objects.create_user(
        username='parent_zhang',
        email='parent_zhang@example.com',
        password='password123',
        role='parent',
        phone='13800138000',
        first_name='张',
        last_name='家长'
    )
    print(f"✓ 已创建家长账号: {parent.username}")
except:
    parent = User.objects.get(username='parent_zhang')
    print(f"  家长账号已存在: {parent.username}")

# 2. 创建学生账号
try:
    student = User.objects.create_user(
        username='student_zhang',
        email='student_zhang@example.com',
        password='password123',
        role='student',
        phone='13900139000',
        first_name='张',
        last_name='小明'
    )
    print(f"✓ 已创建学生账号: {student.username}")
except:
    student = User.objects.get(username='student_zhang')
    print(f"  学生账号已存在: {student.username}")

# 3. 创建学生档案（可选）
try:
    StudentProfile.objects.create(
        user=student,
        grade='grade3-6',
        school='某某小学',
        parent_phone='13800138000'
    )
    print(f"✓ 已创建学生档案")
except:
    print("  学生档案已存在")

# 4. 建立家长-学生关联
try:
    relation = ParentStudentRelation.objects.create(
        parent=parent,
        student=student,
        relationship='parent'
    )
    print(f"✓ 已建立关联: {parent.username} -> {student.username}")
except Exception as e:
    relation = ParentStudentRelation.objects.get(parent=parent, student=student)
    print(f"  关联已存在: {parent.username} -> {student.username}")
    print(f"  错误: {e}")

print("=" * 50)
print("查询关联关系:")
print("=" * 50)

# 查询家长的所有学生
children = parent.children.all()
print(f"\n家长 '{parent.username}' 的学生:")
for relation in children:
    print(f"  - {relation.student.username} (关系: {relation.get_relationship_display()})")

# 查询学生的所有家长
parents = student.parents.all()
print(f"\n学生 '{student.username}' 的家长:")
for relation in parents:
    print(f"  - {relation.parent.username} (关系: {relation.get_relationship_display()})")

print("\n" + "=" * 50)
print("完成！")
print("=" * 50)

# 在Django Shell中使用示例：
"""
from accounts.models import User, ParentStudentRelation

# 获取现有用户
parent = User.objects.get(username='parent_zhang')
student = User.objects.get(username='student_zhang')

# 创建关联
relation = ParentStudentRelation.objects.create(
    parent=parent,
    student=student,
    relationship='parent'
)

# 查询
print(parent.children.all())  # 查看家长的学生
print(student.parents.all())  # 查看学生的家长
"""


