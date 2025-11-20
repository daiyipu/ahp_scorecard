@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ==================================================
echo    层次综合模糊法评分卡系统 - Windows安装程序
echo ==================================================
echo.

:: 检查Python环境
echo 检查Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Python，请先安装Python 3.8或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: 检查Python版本
for /f "tokens=2" %%i in ('python -c "import sys; print(sys.version)"') do set PYTHON_VERSION=%%i
echo ✓ Python版本: !PYTHON_VERSION!

:: 检查pip是否可用
python -m pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到pip，请先安装pip
    pause
    exit /b 1
)

echo ✓ pip可用

:: 询问是否创建虚拟环境
set /p CREATE_VENV="是否创建Python虚拟环境？(推荐) [y/N]: "
if /i "!CREATE_VENV!"=="y" (
    echo 创建虚拟环境...
    python -m venv ahp_venv
    call ahp_venv\Scripts\activate.bat
    echo ✓ 虚拟环境已创建并激活
)

:: 安装依赖
echo.
echo 安装项目依赖...
python -m pip install -r requirements.txt

if %errorlevel% equ 0 (
    echo ✓ 依赖安装完成
) else (
    echo ✗ 依赖安装失败
    pause
    exit /b 1
)

echo.
echo ==================================================
echo           安装完成！
echo ==================================================
echo.
echo 启动系统方式：
echo 1. 使用启动脚本: python run_app.py
echo 2. 直接启动: streamlit run streamlit_app.py
echo.
echo 系统将在浏览器中打开: http://localhost:8501
echo.
echo 快速启动命令：
echo   python run_app.py
echo.
echo 如需帮助，请查看 README.md 文件
echo ==================================================
echo.
pause