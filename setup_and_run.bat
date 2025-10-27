@echo off
chcp 65001 >nul
echo ====================================
echo 中小学生课外英语阅读馆 - 初始化脚本
echo ====================================
echo.

REM 激活conda环境
echo [1/5] 激活conda环境...
call conda activate english_reading
if errorlevel 1 (
    echo 错误: 无法激活conda环境
    echo 请确保已安装Anaconda并创建了english_reading环境
    echo.
    echo 创建环境命令:
    echo conda create -n english_reading python=3.11 -y
    pause
    exit /b 1
)

REM 检查Python版本
echo.
echo [2/5] 检查Python版本...
python --version
python -c "import sys; print('Python路径:', sys.executable)"

REM 安装依赖
echo.
echo [3/5] 安装/更新依赖包...
pip install -r requirements.txt
if errorlevel 1 (
    echo 错误: 依赖安装失败
    pause
    exit /b 1
)

REM 生成迁移文件
echo.
echo [4/5] 生成数据库迁移文件...
python manage.py makemigrations
if errorlevel 1 (
    echo 警告: 迁移文件生成失败，可能是数据库连接问题
)

REM 执行迁移
echo.
echo [5/5] 执行数据库迁移...
python manage.py migrate
if errorlevel 1 (
    echo 错误: 数据库迁移失败
    echo 请检查MySQL服务是否运行，数据库是否已创建
    pause
    exit /b 1
)

echo.
echo ====================================
echo 初始化完成！
echo ====================================
echo.
echo 请运行 run.bat 启动服务器
echo 或手动执行: python manage.py runserver
echo.
pause


