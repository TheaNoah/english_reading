@echo off
chcp 65001 >nul
echo ====================================
echo 修复数据库表缺失问题
echo ====================================
echo.

echo 步骤1: 激活conda环境...
call conda activate english_reading
echo.

echo 步骤2: 生成迁移文件...
python manage.py makemigrations
echo.

echo 步骤3: 执行数据库迁移...
python manage.py migrate
echo.

echo ====================================
echo 完成！现在可以启动服务器了
echo ====================================
echo.
echo 运行: python manage.py runserver
echo 或双击: start_server.bat
echo.
pause











