@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
set PY=python
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
echo ==== %date% %time% ==== >> apply.log
%PY% apply_filter.py >> apply.log 2>&1
echo exit %errorlevel% >> apply.log
