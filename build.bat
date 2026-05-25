@echo off
title Zicha Review - Build EXE

echo ========================================
echo   Legal Self-Inspection Review Tool
echo   Build Windows EXE
echo ========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3.10+ required
    echo   Download: https://www.python.org/downloads/
    echo   Check: "Add Python to PATH" during install
    pause
    exit /b 1
)
echo [OK] Python found

echo.
echo [1/4] Installing dependencies...
pip install python-docx PyMuPDF pyyaml requests gradio pyinstaller --quiet
if errorlevel 1 (
    echo [ERROR] Failed to install packages
    pause
    exit /b 1
)

echo [2/4] Configuring API Key...
if not exist .env (
    set /p apikey=Enter DeepSeek API Key: 
    echo DEEPSEEK_API_KEY=!apikey!> .env
    echo [OK] API Key saved
) else (
    echo [OK] API Key already configured
)

echo [3/4] Building EXE (this takes ~3 minutes)...
pyinstaller --onefile --console --name "ZichaReview" --add-data "criteria.yaml;." --hidden-import docx --hidden-import fitz --hidden-import yaml --hidden-import requests --hidden-import gradio --collect-all gradio web_app.py

if errorlevel 1 (
    echo [ERROR] Build failed
    pause
    exit /b 1
)

echo [4/4] Copying config files...
copy .env dist\.env >nul 2>&1
copy criteria.yaml dist\criteria.yaml >nul 2>&1

echo.
echo ========================================
echo   BUILD COMPLETE!
echo.
echo   dist\ZichaReview.exe   - Double-click to run
echo   dist\.env               - API Key config
echo.
echo   After launching, open http://localhost:7860
echo ========================================
echo.
pause
