# 中小学生课外英语阅读馆

Django 3.2 + MySQL 8.0 + Bootstrap 5 + HTMX 开发的英语阅读培训管理平台

## 项目简介

面向中小学生的课外英语阅读培训管理平台，支持学生、家长、教师和管理员四种角色协同工作。

## 技术栈

- **后端**: Django 3.2.19
- **数据库**: MySQL 8.0+
- **前端**: Django模板 + HTMX + Bootstrap 5
- **其他**: python-decouple, pillow, django-crispy-forms, crispy-bootstrap5

## 功能模块

### 1. 用户管理系统
- 多角色注册与登录（学生、家长、教师、管理员）
- 个人信息管理
- 家长-学生关联绑定
- 基于角色的权限控制

### 2. 课程管理系统
- 课程CRUD操作
- 按年级和难度分类
- 课程搜索与筛选
- 课程报名功能

### 3. 教学资源系统
- 资源上传与下载
- 支持PDF、Word、视频等多种格式
- 资源分类管理

### 4. 作业管理系统
- 作业布置与提交
- 作业批改与评分
- 成绩反馈
- 作业历史记录

### 5. 支付管理系统
- 订单生成与管理
- 支付状态跟踪
- 交易记录

### 6. 数据分析系统
- 成绩统计
- 学习进度分析
- 数据可视化

### 7. 通知系统
- 作业提醒
- 课程更新
- 系统公告

## 安装部署

### 环境要求

- Python 3.10+
- MySQL 8.0+
- Anaconda

### 1. 创建数据库

使用MySQL Workbench或命令行执行：

```bash
mysql -u root -p < create_database.sql
```

### 2. 创建虚拟环境并安装依赖

```bash
# 创建conda环境
conda create -n english_reading python=3.10 -y

# 激活环境
conda activate english_reading

# 安装依赖
pip install -r requirements.txt
```

### 3. 初始化数据库

```bash
# 生成迁移文件
python manage.py makemigrations

# 执行迁移
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser
```

### 4. 运行开发服务器

```bash
python manage.py runserver
```

访问 http://127.0.0.1:8000 即可使用系统。

访问 http://127.0.0.1:8000/admin 进入管理后台。

## 项目结构

```
english/
├── english_reading/          # Django项目配置
│   ├── settings.py          # 项目设置
│   ├── urls.py              # 主URL配置
│   └── wsgi.py              # WSGI配置
├── accounts/                 # 用户管理应用
├── courses/                  # 课程管理应用
├── materials/                # 教学资源应用
├── assignments/              # 作业管理应用
├── payments/                 # 支付管理应用
├── analytics/                # 数据分析应用
├── notifications/            # 通知系统应用
├── templates/                # HTML模板
├── static/                   # 静态文件
├── media/                    # 媒体文件
├── manage.py                 # Django管理脚本
├── requirements.txt          # Python依赖
└── create_database.sql       # 数据库创建脚本
```

## 默认账号

创建超级用户后，可以登录管理后台创建各种角色的测试账号。

## 注意事项

1. **SECRET_KEY**: 生产环境请务必修改 `settings.py` 中的 `SECRET_KEY`
2. **DEBUG**: 生产环境请设置 `DEBUG = False`
3. **ALLOWED_HOSTS**: 生产环境请配置正确的域名
4. **数据库密码**: 请妥善保管数据库密码
5. **静态文件**: 生产环境需要配置 `STATIC_ROOT` 和 `MEDIA_ROOT`

## 许可证

本项目仅供学习和教育使用。

## 联系方式

如有问题，请联系开发团队。


