@echo off
echo 启动Django开发服务器...
echo.

REM 激活conda环境
call conda activate english_reading

REM 运行服务器
python manage.py runserver

pause


