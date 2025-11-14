# 中小学生课外英语阅读馆管理系统

一个基于 Django 的在线英语阅读培训平台，支持课程管理、作业提交、成绩统计、在线支付等完整功能。

## 📚 系统功能

### 1️⃣ 用户角色
- **学生**：查看课程、提交作业、查看成绩、评价教师
- **家长**：为孩子购买课程、查看学习进度、管理支付
- **教师**：发布课程、布置作业、批改作业、查看评价、统计成绩
- **管理员**：用户管理、课程审核、财务统计、数据分析

### 2️⃣ 核心功能
- ✅ 课程管理（按年级、难度分类）
- ✅ 作业系统（布置、提交、批改、反馈）
- ✅ 教学资源（上传、下载、分类管理）
- ✅ 在线支付（支付宝、微信、模拟支付）
- ✅ 学习进度跟踪（成绩统计、完成率）
- ✅ 教师评价系统（学生和家长可评价）
- ✅ 自动通知提醒（作业截止、课程开始、订单支付）
- ✅ 财务报表（收入统计、数据导出）

## 🚀 快速启动

### 环境要求
- Python 3.11+
- Django 4.2+
- Anaconda（推荐）

### 安装步骤

1. **激活环境**
```bash
conda activate english_reading
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **初始化数据库**
```bash
python manage.py migrate
```

4. **创建超级用户**（管理员账号）
```bash
# Windows
创建超级用户.bat

# 或手动运行
python manage.py createsuperuser
```

5. **启动服务器**
```bash
# Windows
start_server.bat

# 或手动运行
python manage.py runserver
```

6. **访问系统**
- 前台首页：`http://127.0.0.1:8000/`
- 管理后台：`http://127.0.0.1:8000/admin-panel/`

## 📁 项目结构

```
english/
├── accounts/           # 用户账号管理
├── courses/            # 课程管理
├── assignments/        # 作业管理
├── materials/          # 教学资源
├── payments/           # 支付管理
├── notifications/      # 通知系统
├── analytics/          # 数据统计
├── admin_panel/        # 管理后台
├── templates/          # 模板文件
├── static/             # 静态资源
├── media/              # 用户上传文件
├── english_reading/    # 项目配置
├── manage.py           # Django 管理脚本
├── requirements.txt    # 依赖包列表
└── README.md           # 项目说明
```

## 👥 默认测试账号

建议创建以下测试账号：

| 角色 | 用户名 | 密码 | 说明 |
|------|--------|------|------|
| 管理员 | admin | admin123 | 系统管理员 |
| 教师 | teacher | teacher123 | 发布课程、批改作业 |
| 学生 | student | student123 | 学习课程、提交作业 |
| 家长 | parent | parent123 | 为孩子购买课程 |

## 🔧 管理员功能

### 访问管理后台
1. 使用管理员账号登录
2. 首页点击"进入管理后台"或直接访问 `/admin-panel/`

### 主要功能模块
1. **用户与权限** - 用户管理、审核注册、档案管理
2. **课程与资源** - 课程管理、资源管理、报名管理
3. **交易与财务** - 订单管理、支付记录、财务统计
4. **数据与报表** - 成绩统计、趋势分析、导出报表
5. **通知与反馈** - 通知管理、群发通知、发送提醒、评价管理

### 发送提醒通知
- 在管理后台 → 通知与反馈 → 点击"发送提醒"按钮
- 或命令行运行：`python manage.py send_reminders`

## 📝 使用说明

### 家长购买课程流程
1. 家长账号登录
2. 首页 → "我的孩子" → 关联学生账号
3. 浏览课程 → 选择课程 → 为指定孩子报名
4. 订单支付 → 模拟支付/支付宝/微信
5. 支付成功后，孩子可访问课程资源

### 教师教学流程
1. 发布课程（我的课程 → 创建课程）
2. 上传教学资源（课程详情 → 上传资源）
3. 布置作业（作业管理 → 布置作业）
4. 批改作业（作业详情 → 点击学生提交记录 → 批改）
5. 查看评价（我的评价）
6. 查看统计（成绩统计）

### 学生学习流程
1. 查看我的课程（由家长购买开通）
2. 查看课程资源（课程详情 → 下载资料）
3. 完成作业（我的作业 → 提交作业）
4. 查看成绩（作业详情 → 查看反馈）
5. 评价教师（评价教师 → 选择课程评价）

## 🛠️ 技术栈

- **后端框架**：Django 4.2
- **数据库**：SQLite（开发）/ MySQL/PostgreSQL（生产）
- **前端**：Bootstrap 5 + Bootstrap Icons
- **模板引擎**：Django Templates
- **表单**：Django Forms + Crispy Forms

## 📦 依赖包

主要依赖（详见 `requirements.txt`）：
- Django 4.2+
- django-crispy-forms
- crispy-bootstrap5
- Pillow（图片处理）
- openpyxl（Excel导出）

## ⚙️ 配置说明

### 数据库配置
默认使用 SQLite，生产环境建议修改 `english_reading/settings.py` 中的 `DATABASES` 配置。

### 媒体文件
用户上传的文件存储在 `media/` 目录下：
- `media/resources/` - 教学资源
- `media/submissions/` - 作业提交

### 静态文件
自定义样式文件：`static/css/custom.css`

## 🎯 开发建议

### 初始化测试数据
```bash
# 创建管理员
python manage.py createsuperuser

# 在管理后台创建测试用户、课程、作业等
```

### 定时任务设置（可选）
每天自动发送提醒通知：
```bash
# Windows 任务计划程序
程序：python.exe 的完整路径
参数：manage.py send_reminders 的完整路径
触发器：每天 08:00
```

## 📞 技术支持

如有问题，请查看：
- 快速启动指南：`快速启动指南.md`
- Django 官方文档：https://docs.djangoproject.com/

## 📄 许可证

本项目仅供学习交流使用。
