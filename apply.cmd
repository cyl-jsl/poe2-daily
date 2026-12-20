@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
echo ==== %date% %time% ==== >> apply.log
"%LOCALAPPDATA%\Programs\Python\Python312\python.exe" apply_filter.py >> apply.log 2>&1
echo exit %errorlevel% >> apply.log
