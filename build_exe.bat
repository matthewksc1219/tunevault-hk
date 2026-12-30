@echo off
chcp 65001 >nul
cd /d %~dp0
python -m pip install --upgrade pyinstaller
python -m PyInstaller --onefile --windowed --name TuneVaultHK --icon icon-256.png app.py
echo 完成：dist\TuneVaultHK.exe（未簽署，SmartScreen 撳「更多資訊 - 仍要執行」）
pause
