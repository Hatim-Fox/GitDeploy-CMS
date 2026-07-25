DARK_STYLE = """
/* ===== Global ===== */
* {
    font-family: 'Segoe UI', 'SF Pro Text', sans-serif;
    font-size: 13px;
    color: #c9d1d9;
    outline: none;
}

QMainWindow, QDialog {
    background-color: #0d1117;
}

QWidget {
    background-color: #0d1117;
}

/* ===== Labels ===== */
QLabel {
    color: #c9d1d9;
    background: transparent;
}

QLabel#title_label {
    font-size: 20px;
    font-weight: 700;
    color: #f0f6fc;
}

QLabel#subtitle_label {
    font-size: 12px;
    color: #8b949e;
}

QLabel#section_label {
    font-size: 11px;
    font-weight: 600;
    color: #8b949e;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* ===== Sidebar ===== */
QFrame#sidebar {
    background-color: #010409;
    border-right: 1px solid #21262d;
    min-width: 220px;
    max-width: 220px;
}

/* ===== Project List ===== */
QListWidget#project_list {
    background-color: transparent;
    border: none;
    padding: 4px;
}

QListWidget#project_list::item {
    background-color: transparent;
    color: #8b949e;
    padding: 10px 14px;
    border-radius: 6px;
    margin: 2px 4px;
    border: none;
}

QListWidget#project_list::item:hover {
    background-color: #161b22;
    color: #c9d1d9;
}

QListWidget#project_list::item:selected {
    background-color: #1e242a;
    color: #e6edf3;
    border-left: 2px solid #58a6ff;
}

/* ===== Main content area ===== */
QFrame#content_area {
    background-color: #0d1117;
}

/* ===== Header Bar ===== */
QFrame#header_bar {
    background-color: #010409;
    border-bottom: 1px solid #21262d;
    min-height: 56px;
    max-height: 56px;
    padding: 0 16px;
}

/* ===== Buttons ===== */
QPushButton {
    background-color: #21262d;
    color: #c9d1d9;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 5px 16px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #30363d;
    border-color: #8b949e;
    color: #f0f6fc;
}

QPushButton:pressed {
    background-color: #282e36;
}

QPushButton:disabled {
    color: #484f58;
    border-color: #21262d;
    background-color: #161b22;
}

QPushButton#primary_btn {
    background-color: #238636;
    color: #ffffff;
    border: 1px solid #2ea043;
    font-weight: 600;
}

QPushButton#primary_btn:hover {
    background-color: #2ea043;
    border-color: #3fb950;
}

QPushButton#primary_btn:disabled {
    background-color: #21262d;
    color: #484f58;
    border-color: #21262d;
}

QPushButton#danger_btn {
    background-color: #da3633;
    color: #ffffff;
    border: 1px solid #f85149;
}

QPushButton#danger_btn:hover {
    background-color: #f85149;
}

QPushButton#ghost_btn {
    background-color: transparent;
    border: none;
    color: #8b949e;
    padding: 5px 10px;
}

QPushButton#ghost_btn:hover {
    color: #58a6ff;
    background-color: #1e242a;
}

QPushButton#add_btn {
    background-color: #21262d;
    border: 1px solid #30363d;
    color: #58a6ff;
    border-radius: 6px;
    padding: 7px 12px;
    font-weight: 500;
    text-align: left;
}

QPushButton#add_btn:hover {
    background-color: #30363d;
    border-color: #8b949e;
    color: #79c0ff;
}

QPushButton#add_btn:pressed {
    background-color: #282e36;
}

/* ===== Inputs ===== */
QLineEdit, QTextEdit, QDoubleSpinBox {
    background-color: #010409;
    color: #c9d1d9;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 6px 10px;
    selection-background-color: #1f6feb;
}

QLineEdit:focus, QTextEdit:focus, QDoubleSpinBox:focus {
    border-color: #58a6ff;
    background-color: #0d1117;
}

QLineEdit:disabled {
    color: #484f58;
    background-color: #161b22;
}

QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    background-color: #21262d;
    border: none;
    width: 16px;
}

/* ===== Checkbox ===== */
QCheckBox {
    spacing: 8px;
    color: #c9d1d9;
}

QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 3px;
    border: 1px solid #30363d;
    background-color: #010409;
}

QCheckBox::indicator:checked {
    background-color: #1f6feb;
    border-color: #58a6ff;
    image: none;
}

QCheckBox::indicator:hover {
    border-color: #58a6ff;
}

/* ===== Tabs ===== */
QTabWidget::pane {
    border: none;
    background-color: #0d1117;
}

QTabBar {
    background-color: transparent;
}

QTabBar::tab {
    background-color: transparent;
    color: #8b949e;
    padding: 10px 20px;
    border: none;
    border-bottom: 2px solid transparent;
    margin-right: 2px;
}

QTabBar::tab:selected {
    color: #f0f6fc;
    border-bottom: 2px solid #f78166;
}

QTabBar::tab:hover:!selected {
    color: #c9d1d9;
    background-color: #161b22;
}

/* ===== List Widget (changes list in commit) ===== */
QListWidget {
    background-color: #010409;
    border: 1px solid #21262d;
    border-radius: 6px;
    padding: 4px;
}

QListWidget::item {
    padding: 7px 12px;
    border-radius: 4px;
    color: #c9d1d9;
}

QListWidget::item:hover {
    background-color: #161b22;
}

QListWidget::item:selected {
    background-color: #1e242a;
    color: #e6edf3;
}

/* ===== ComboBox ===== */
QComboBox {
    background-color: #21262d;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 5px 10px;
    color: #c9d1d9;
    min-width: 180px;
}

QComboBox:hover {
    border-color: #8b949e;
}

QComboBox::drop-down {
    border: none;
    width: 24px;
}

QComboBox::down-arrow {
    width: 10px;
    height: 10px;
}

QComboBox QAbstractItemView {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 6px;
    selection-background-color: #1f6feb33;
    color: #c9d1d9;
}

/* ===== Splitter ===== */
QSplitter::handle {
    background-color: #21262d;
    width: 1px;
}

/* ===== ScrollBar ===== */
QScrollBar:vertical {
    background-color: transparent;
    width: 14px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background-color: rgba(139, 148, 158, 0.3);
    min-height: 30px;
    border-radius: 7px;
    margin: 3px;
}

QScrollBar::handle:vertical:hover {
    background-color: rgba(139, 148, 158, 0.5);
}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    border: none;
    background: none;
    height: 0px;
}

QScrollBar:horizontal {
    background-color: transparent;
    height: 14px;
    margin: 0px;
}

QScrollBar::handle:horizontal {
    background-color: rgba(139, 148, 158, 0.3);
    min-width: 30px;
    border-radius: 7px;
    margin: 3px;
}

QScrollBar::handle:horizontal:hover {
    background-color: rgba(139, 148, 158, 0.5);
}

QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    background: none;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    border: none;
    background: none;
    width: 0px;
}

/* ===== Form Layout ===== */
QFormLayout {
    spacing: 12px;
}

/* ===== Status Bar ===== */
QStatusBar {
    background-color: #010409;
    border-top: 1px solid #21262d;
    color: #8b949e;
    font-size: 12px;
    padding: 0 8px;
}

QStatusBar QLabel {
    color: #8b949e;
    padding: 3px 6px;
}

/* ===== MessageBox ===== */
QMessageBox {
    background-color: #161b22;
}

QMessageBox QPushButton {
    min-width: 80px;
}

/* ===== ToolTip ===== */
QToolTip {
    background-color: #1c2128;
    color: #c9d1d9;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 5px 8px;
}

/* ===== Progress Dialog ===== */
QProgressDialog {
    background-color: #161b22;
}

/* ===== Separator ===== */
QFrame[frameShape="4"], QFrame[frameShape="5"] {
    color: #21262d;
}

/* ===== AI Panel ===== */
QWidget#ai_panel {
    background-color: #010409;
}

QFrame#ai_preview_frame {
    border-radius: 8px;
    margin: 8px;
}

QTextEdit#chat_input {
    background-color: #0d1117;
    border: 1px solid #30363d;
    border-radius: 18px;
    padding: 8px 14px;
    color: #c9d1d9;
    font-size: 13px;
}

QTextEdit#chat_input:focus {
    border: 1px solid #8957e5;
    background-color: #0d1117;
}

QPushButton#chat_send_btn {
    background-color: #8957e5;
    border: none;
    border-radius: 18px;
}

QPushButton#chat_send_btn:hover {
    background-color: #9e6cfc;
}

QPushButton#chat_send_btn:pressed {
    background-color: #7241cf;
}

QPushButton#chat_send_btn:disabled {
    background-color: #21262d;
}
"""
