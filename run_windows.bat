@echo off
chcp 65001 >nul
title Windows WizTree - 磁盘空间分析工具

echo Windows WizTree - 磁盘空间分析工具
echo ========================================

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python 未安装或未添加到 PATH
    echo 请从 https://www.python.org 下载并安装 Python 3.7+
    echo 安装时请勾选 "Add Python to PATH"
    pause
    exit /b 1
)

REM 检查是否在虚拟环境中
if "%VIRTUAL_ENV%"=="" (
    echo 创建虚拟环境...
    if not exist "venv" (
        python -m venv venv
        echo 虚拟环境创建完成
    )

    echo 激活虚拟环境...
    call venv\Scripts\activate.bat

    echo 安装依赖包...
    if exist "requirements.txt" (
        pip install -r requirements.txt
    ) else (
        echo 安装核心依赖...
        pip install matplotlib numpy psutil
    )
)

echo.
echo 启动 Windows WizTree...
python run.py

echo.
echo 程序已退出，按任意键关闭窗口...
pause >nul