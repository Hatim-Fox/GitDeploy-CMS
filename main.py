import sys
import os
import ctypes

# Add the project root to the python path so imports work correctly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont, QIcon
from ui.main_window import MainWindow
from ui.style import DARK_STYLE
from core.local_service import LocalServiceManager

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def main():
    # Fix for Windows taskbar icon
    if os.name == 'nt':
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('mycompany.gitdeploycms.1.0.0')

    app = QApplication(sys.argv)

    # Start local AI sidecar silently if AI-API.exe is placed beside this app
    local_service = LocalServiceManager()
    local_service.start()
    app.aboutToQuit.connect(local_service.stop)
    
    # Set App Icon (try .ico, fallback to .png which needs no imageformat plugin)
    icon_path = resource_path(os.path.join("assets", "icon.ico"))
    png_path = resource_path(os.path.join("assets", "icon.png"))
    app_icon = QIcon(icon_path)
    if app_icon.isNull() and os.path.exists(png_path):
        app_icon = QIcon(png_path)
    elif os.path.exists(png_path):
        app_icon.addFile(png_path)
    app.setWindowIcon(app_icon)
    
    # Modern font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Apply dark theme
    app.setStyleSheet(DARK_STYLE)

    window = MainWindow()
    window.setWindowIcon(app_icon)
    window.show()

    # Ensure Windows taskbar/titlebar uses the embedded EXE icon even if Qt ICO plugin is missing
    if os.name == "nt" and getattr(sys, "frozen", False):
        try:
            hicon = ctypes.windll.shell32.ExtractIconW(0, sys.executable, 0)
            if hicon and hicon > 1:
                hwnd = int(window.winId())
                WM_SETICON = 0x0080
                ctypes.windll.user32.SendMessageW(hwnd, WM_SETICON, 0, hicon)
                ctypes.windll.user32.SendMessageW(hwnd, WM_SETICON, 1, hicon)
        except Exception:
            pass
    
    exit_code = app.exec()
    local_service.stop()
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
