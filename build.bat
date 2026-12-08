@echo off
echo =======================================================
echo Build GitDeploy-CMS.exe
echo =======================================================

echo.
echo [1] Installing required libraries...
pip install -r requirements.txt
pip install pyinstaller

echo.
echo [1.5] Incrementing version...
python scripts\bump_version.py core\config.py --pattern "APP_VERSION\s*=\s*\"(\d+)\.(\d+)\.(\d+)\""
python scripts\bump_version.py README.md --pattern "version-(\d+)\.(\d+)\.(\d+)"

echo.
echo [2] Building GitDeploy-CMS.exe...
pyinstaller --noconfirm --onefile --windowed --icon=assets\icon.ico --add-data "assets;assets" --name GitDeploy-CMS main.py

echo.
echo =======================================================
echo [SUCCESS] GitDeploy-CMS.exe is ready in the dist\ folder!
echo =======================================================
pause
