@echo off
echo =======================================================
echo Build GitDeploy-CMS.exe
echo =======================================================

echo.
echo [1] Installing required libraries...
pip install -r requirements.txt
pip install pyinstaller

echo.
echo [2] Building GitDeploy-CMS.exe...
pyinstaller --noconfirm --onefile --windowed --icon=assets\icon.ico --add-data "assets;assets" --name GitDeploy-CMS main.py

echo.
echo =======================================================
echo [SUCCESS] GitDeploy-CMS.exe is ready in the dist\ folder!
echo =======================================================
pause
