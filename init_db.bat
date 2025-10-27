@echo off
echo ====================================
echo 初始化Django数据库
echo ====================================
echo.

REM 激活conda环境
echo [1/4] 激活conda环境...
call conda activate english_reading
echo.

REM 生成迁移文件
echo [2/4] 生成数据库迁移文件...
python manage.py makemigrations
echo.

REM 执行迁移
echo [3/4] 执行数据库迁移...
python manage.py migrate
echo.

REM 创建超级用户
echo [4/4] 创建超级用户...
echo 请根据提示输入用户名、邮箱和密码
python manage.py createsuperuser
echo.

echo ====================================
echo 数据库初始化完成！
echo ====================================
echo.
echo 现在可以运行 run.bat 启动服务器
echo.
pause


