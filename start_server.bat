@echo off
chcp 65001 >nul
echo ====================================
echo 启动Django开发服务器
echo ====================================
echo.

REM 激活conda环境
call conda activate english_reading

REM 启动服务器
echo 正在启动服务器...
echo 访问地址: http://127.0.0.1:8000
echo.
python manage.py runserver

pause

