@echo off
chcp 65001 >nul
cd /d %~dp0
where python >nul 2>nul || (echo 請先到 python.org 安裝 Python 3.10+，安裝時勾 Add to PATH & pause & exit /b)
python app.py
pause
