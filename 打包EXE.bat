@echo off
chcp 65001 >nul
title 法定自查工具 - 生成 EXE

echo ========================================
echo   法定自查制度审查工具
echo   生成 Windows EXE
echo ========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 需要 Python 3.10+
    echo    https://www.python.org/downloads/
    echo    ⚠️ 安装时勾选 "Add Python to PATH"
    pause & exit /b 1
)

echo [1/4] 安装依赖...
pip install python-docx PyMuPDF pyyaml requests gradio pyinstaller --quiet
echo.

if not exist .env (
    echo [2/4] 配置 API Key
    set /p apikey=请输入 DeepSeek API Key: 
    echo DEEPSEEK_API_KEY=!apikey!> .env
)

echo [3/4] 打包中（约 3 分钟）...
pyinstaller --onefile --console --name "ZichaReview" ^
    --add-data "criteria.yaml;." ^
    --hidden-import docx --hidden-import fitz ^
    --hidden-import yaml --hidden-import requests ^
    --hidden-import gradio ^
    --collect-all gradio ^
    web_app.py

if errorlevel 1 (
    echo ❌ 打包失败
    pause & exit /b 1
)

echo [4/4] 整理文件...
copy .env dist\.env >nul 2>&1
copy criteria.yaml dist\criteria.yaml >nul 2>&1

echo.
echo ========================================
echo   ✅ 完成！
echo.
echo   dist\ZichaReview.exe  → 双击运行
echo   dist\.env              → API Key 配置
echo.
echo   启动后打开 http://localhost:7860
echo ========================================
echo.
echo 按任意键退出...
pause >nul
