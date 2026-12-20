@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
echo ==== %date% %time% ==== >> run.log
"%LOCALAPPDATA%\Programs\Python\Python312\python.exe" daily_report.py >> run.log 2>&1
echo exit %errorlevel% >> run.log
