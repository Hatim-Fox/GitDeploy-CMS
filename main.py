import sys
import os
import ctypes

# Add the project root to the python path so imports work correctly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont, QIcon
from ui.main_window import MainWindow
from ui.style import DARK_STYLE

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
    
    # Set App Icon
    icon_path = resource_path(os.path.join("assets", "icon.ico"))
    app_icon = QIcon(icon_path)
    app.setWindowIcon(app_icon)
    
    # Modern font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Apply dark theme
    app.setStyleSheet(DARK_STYLE)

    window = MainWindow()
    window.setWindowIcon(app_icon)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
