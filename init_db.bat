@echo off
chcp 65001 >nul
echo ====================================
echo 初始化Django数据库
echo ====================================
echo.

REM 激活conda环境
call conda activate english_reading

REM 执行迁移
echo [1/2] 执行数据库迁移...
python manage.py migrate
echo.

REM 创建超级用户
echo [2/2] 创建超级用户（可选，按 Ctrl+C 跳过）...
echo 建议设置：用户名=admin, 密码=admin123, 邮箱留空
python manage.py createsuperuser
echo.

echo ====================================
echo 初始化完成！运行 start_server.bat 启动服务器
echo ====================================
pause


