@echo off
chcp 65001 >nul
echo ====================================
echo 创建Django超级用户
echo ====================================
echo.

REM 激活conda环境
call conda activate english_reading

REM 创建超级用户
python manage.py createsuperuser

echo.
echo 创建完成！
pause


