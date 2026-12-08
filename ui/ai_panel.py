import json
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton,
    QLabel, QFrame, QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt, Signal, QThread, QObject, QEvent
from PySide6.QtGui import QTextCursor

from ui import icons
from core.ai_engine import (
    AIEngine, AIAction,
    ACTION_ADD_ITEM, ACTION_UPDATE_ITEM, ACTION_DELETE_ITEM,
    ACTION_UPDATE_OBJ, ACTION_BATCH_UPDATE, ACTION_BATCH_DELETE, ACTION_NONE
)
from core.ai_config import AIConfig

# --- Background Worker for AI Requests ---
class AIWorkerSignals(QObject):
    finished = Signal(object) # Returns AIAction
    error = Signal(str)

class AIWorker(QThread):
    def __init__(self, engine, user_command, active_schema, active_data, all_schemas, active_item=None):
        super().__init__()
        self.engine = engine
        self.user_command = user_command
        self.active_schema = active_schema
        self.active_data = active_data
        self.all_schemas = all_schemas
        self.active_item = active_item
        self.signals = AIWorkerSignals()

    def run(self):
        try:
            action = self.engine.execute(
                self.user_command,
                self.active_schema,
                self.active_data,
                self.all_schemas,
                self.active_item
            )
            self.signals.finished.emit(action)
        except Exception as e:
            self.signals.error.emit(str(e))


# --- UI Components ---
class ChatMessage(QWidget):
    def __init__(self, text: str, is_user: bool = False, icon_name: str = None, icon_color: str = None):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        
        frame = QFrame()
        frame.setObjectName("chat_bubble_user" if is_user else "chat_bubble_ai")
        frame_layout = QHBoxLayout(frame)
        frame_layout.setContentsMargins(12, 10, 12, 10)
        frame_layout.setSpacing(8)
        
        if icon_name:
            icon_lbl = QLabel()
            pix = icons.icon(icon_name, icon_color or ("#ffffff" if is_user else "#a371f7"), 16).pixmap(16, 16)
            icon_lbl.setPixmap(pix)
            frame_layout.addWidget(icon_lbl, 0, Qt.AlignTop)
        
        lbl = QLabel(text)
        lbl.setWordWrap(True)
        lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lbl.setStyleSheet("color: #e6edf3; font-size: 13px; line-height: 1.4; background: transparent;")
            
        frame_layout.addWidget(lbl)
        
        # Apply inline styles to bubbles to avoid style.py conflicts
        if is_user:
            frame.setStyleSheet("""
                QFrame#chat_bubble_user {
                    background-color: #1f6feb;
                    border-radius: 12px;
                    border-bottom-right-radius: 2px;
                    max-width: 270px;
                    border: 1px solid #388bfd;
                }
            """)
        else:
            frame.setStyleSheet("""
                QFrame#chat_bubble_ai {
                    background-color: #161b22;
                    border: 1px solid #30363d;
                    border-radius: 12px;
                    border-top-left-radius: 2px;
                    max-width: 270px;
                }
            """)
        
        container = QHBoxLayout()
        container.setContentsMargins(0,0,0,0)
        if is_user:
            container.addStretch()
            container.addWidget(frame)
        else:
            container.addWidget(frame)
            container.addStretch()
            
        layout.addLayout(container)


class AIPanel(QWidget):
    """Side panel for AI chat and action confirmation."""
    
    # Signal emitted when an AI action is confirmed by the user.
    # Payload: AIAction object
    action_confirmed = Signal(object)
    close_requested = Signal()
    
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        
        # Load config and initialize engine
        self.config = AIConfig.load()
        self.engine = AIEngine(self.config)
        
        self.pending_action = None
        self.setup_ui()
        
    def setup_ui(self):
        self.setFixedWidth(300)
        self.setObjectName("ai_panel")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setObjectName("ai_panel_header")
        header.setFixedHeight(56)
        header.setStyleSheet("""
            QFrame#ai_panel_header {
                background: #010409;
                border-bottom: 1px solid #21262d;
                border-left: 1px solid #21262d;
            }
        """)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(16, 0, 12, 0)
        
        icon_lbl = QLabel()
        icon_lbl.setPixmap(icons.icon("robot", "#a371f7", 18).pixmap(18, 18))
        title_lbl = QLabel("AI Assistant")
        title_lbl.setStyleSheet("font-size:14px; font-weight:600; color:#f0f6fc;")
        
        settings_btn = QPushButton()
        settings_btn.setIcon(icons.icon("settings", "#c9d1d9"))
        settings_btn.setToolTip("AI Settings")
        settings_btn.setCursor(Qt.PointingHandCursor)
        settings_btn.setStyleSheet("QPushButton { padding: 5px 8px; }")
        settings_btn.clicked.connect(self.open_settings)
        
        close_btn = QPushButton()
        close_btn.setIcon(icons.icon("x", "#c9d1d9"))
        close_btn.setToolTip("Close Panel")
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet("QPushButton { padding: 5px 8px; }")
        close_btn.clicked.connect(self.close_requested.emit)
        
        hl.addWidget(icon_lbl)
        hl.addWidget(title_lbl)
        hl.addStretch()
        hl.addWidget(settings_btn)
        hl.addWidget(close_btn)
        layout.addWidget(header)
        
        # Chat History (Scroll Area)
        self.scroll_area = QScrollArea()
        self.scroll_area.setObjectName("ai_scroll_area")
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)
        self.scroll_area.setStyleSheet("""
            QScrollArea#ai_scroll_area {
                background: #0d1117;
                border-left: 1px solid #21262d;
            }
        """)
        
        self.history_widget = QWidget()
        self.history_widget.setStyleSheet("background: transparent;")
        self.history_layout = QVBoxLayout(self.history_widget)
        self.history_layout.setContentsMargins(16, 16, 16, 16)
        self.history_layout.setSpacing(12)
        self.history_layout.addStretch()
        
        self.scroll_area.setWidget(self.history_widget)
        layout.addWidget(self.scroll_area)
        
        self.preview_frame = QFrame()
        self.preview_frame.setObjectName("ai_preview_frame")
        self.preview_frame.hide()
        pl = QVBoxLayout(self.preview_frame)
        pl.setContentsMargins(16, 16, 16, 16)
        pl.setSpacing(12)
        
        self.preview_lbl = QLabel()
        self.preview_lbl.setWordWrap(True)
        self.preview_lbl.setStyleSheet("color: #e6edf3; font-size: 13px; line-height: 1.4; background: transparent;")
        pl.addWidget(self.preview_lbl)
        
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        self.cancel_btn.clicked.connect(self.cancel_action)
        self.confirm_btn = QPushButton("Confirm")
        self.confirm_btn.setCursor(Qt.PointingHandCursor)
        self.confirm_btn.clicked.connect(self.confirm_action)
        btn_row.addWidget(self.cancel_btn)
        btn_row.addWidget(self.confirm_btn)
        pl.addLayout(btn_row)
        layout.addWidget(self.preview_frame)
        
        # Input Area
        self.input_frame = QFrame()
        self.input_frame.setObjectName("ai_input_frame")
        self.input_frame.setStyleSheet("""
            QFrame#ai_input_frame {
                background:#010409;
                border-top:1px solid #21262d;
                border-left:1px solid #21262d;
            }
        """)
        il = QHBoxLayout(self.input_frame)
        il.setContentsMargins(12, 12, 12, 12)
        il.setSpacing(8)
        
        self.input_edit = QTextEdit()
        self.input_edit.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.input_edit.setPlaceholderText("Ask AI to change content...")
        self.input_edit.setStyleSheet("""
            QTextEdit {
                background-color: #0d1117;
                border: 1px solid #30363d;
                border-radius: 20px;
                padding: 10px 14px;
                color: #c9d1d9;
                font-size: 13px;
            }
            QTextEdit:focus {
                border: 1px solid #8957e5;
            }
        """)
        self.input_edit.textChanged.connect(self.adjust_input_height)
        self.input_edit.installEventFilter(self)
        
        self.send_btn = QPushButton()
        self.send_btn.setFixedSize(40, 40)
        self.send_btn.setIcon(icons.icon("send", "#ffffff", 18))
        self.send_btn.setStyleSheet("""
            QPushButton {
                background-color: #8957e5;
                border: none;
                border-radius: 20px;
            }
            QPushButton:hover { background-color: #9e6cfc; }
            QPushButton:pressed { background-color: #7241cf; }
            QPushButton:disabled { background-color: #21262d; }
        """)
        self.send_btn.clicked.connect(self.send_message)
        
        il.addWidget(self.input_edit)
        il.addWidget(self.send_btn, 0, Qt.AlignBottom)
        layout.addWidget(self.input_frame)

        self.add_message("Hello! I am your AI assistant. How can I help you edit your content today?", is_user=False, icon_name="robot", icon_color="#a371f7")
        self.adjust_input_height()

    def adjust_input_height(self):
        doc_height = self.input_edit.document().size().height()
        # Base height is around 18px per line. padding + borders = ~22px.
        target_height = int(doc_height) + 22 
        
        if target_height <= 40:
            target_height = 40
            self.input_edit.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        elif target_height > 120:
            target_height = 120
            self.input_edit.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        else:
            self.input_edit.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            
        self.input_edit.setFixedHeight(target_height)
        self.input_frame.setFixedHeight(target_height + 24)

    def eventFilter(self, obj, event):
        if obj == self.input_edit and event.type() == QEvent.KeyPress:
            if event.key() == Qt.Key_Return and not event.modifiers() & Qt.ShiftModifier:
                self.send_message()
                return True
        return super().eventFilter(obj, event)

    def open_settings(self):
        from ui.ai_settings_dialog import AISettingsDialog
        dlg = AISettingsDialog(self)
        if dlg.exec_():
            self.config = AIConfig.load()
            self.engine.reload_provider()

    def add_message(self, text: str, is_user: bool, icon_name: str = None, icon_color: str = None):
        msg = ChatMessage(text, is_user, icon_name, icon_color)
        # Insert before the stretch if we want them at bottom? Actually we want them to stack top-down
        # Wait, if we use addStretch at the end, we should insert at count()-1
        idx = self.history_layout.count() - 1
        self.history_layout.insertWidget(idx, msg)
        
        # Scroll to bottom
        from PySide6.QtCore import QTimer
        QTimer.singleShot(50, lambda: self.scroll_area.verticalScrollBar().setValue(
            self.scroll_area.verticalScrollBar().maximum()
        ))

    def send_message(self):
        text = self.input_edit.toPlainText().strip()
        if not text:
            return
            
        if not self.config.is_configured():
            self.add_message("AI is not configured. Please click the settings icon to set up your provider.", False, icon_name="alert-triangle", icon_color="#d29922")
            return

        self.input_edit.clear()
        self.adjust_input_height()
        self.add_message(text, is_user=True)
        
        # Disable input while waiting
        self.input_edit.setEnabled(False)
        self.send_btn.setEnabled(False)
        
        # Collect Context
        if not self.main_window.current_content_manager:
            self.on_ai_error("No project is currently loaded.")
            return
            
        idx = self.main_window.tabs.currentIndex()
        if idx < 0:
            self.on_ai_error("No collection is active.")
            return
            
        active_form = self.main_window.tabs.widget(idx)
        active_schema = active_form.schema
        active_data = active_form.data
        all_schemas = self.main_window.current_content_manager.schema.collections
        
        active_item = None
        if active_schema.type == "array" and hasattr(active_form, 'current_item_index') and active_form.current_item_index >= 0:
            try:
                active_item = active_data[active_form.current_item_index]
            except Exception:
                pass
        
        self.worker = AIWorker(self.engine, text, active_schema, active_data, all_schemas, active_item)
        self.worker.signals.finished.connect(self.on_ai_result)
        self.worker.signals.error.connect(self.on_ai_error)
        self.worker.start()

    def on_ai_result(self, action: AIAction):
        self.input_edit.setEnabled(True)
        self.send_btn.setEnabled(True)
        
        if action.error:
            self.add_message(f"Error parsing AI response:\n{action.error}", False, icon_name="x", icon_color="#f85149")
            return
            
        if action.action == ACTION_NONE:
            self.add_message(action.description or "I couldn't determine what action to take.", False, icon_name="alert-triangle", icon_color="#8b949e")
            return
            
        self.add_message(f"Proposed Action: {action.description}", False, icon_name="wand", icon_color="#58a6ff")
        
        if self.config.auto_confirm_safe and action.is_safe:
            self.confirm_action(action=action)
        else:
            self.pending_action = action
            self.show_preview(action)
            
    def on_ai_error(self, err_msg: str):
        self.input_edit.setEnabled(True)
        self.send_btn.setEnabled(True)
        self.add_message(f"Connection Error: {err_msg}", False, icon_name="alert-triangle", icon_color="#f85149")

    def show_preview(self, action: AIAction):
        self.preview_lbl.setText(f"<b>Action:</b> {action.action}<br><b>Target:</b> {action.collection_name}<br><br><b>Details:</b> {action.description}")
        
        if action.is_destructive:
            self.preview_frame.setStyleSheet("""
                QFrame#ai_preview_frame {
                    background-color: rgba(248, 81, 73, 0.1);
                    border: 1px solid rgba(248, 81, 73, 0.4);
                    border-radius: 8px;
                    margin: 8px 16px;
                }
            """)
            self.confirm_btn.setStyleSheet("""
                QPushButton {
                    background-color: #da3633;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 6px 12px;
                    font-weight: bold;
                }
                QPushButton:hover { background-color: #f85149; }
            """)
        else:
            self.preview_frame.setStyleSheet("""
                QFrame#ai_preview_frame {
                    background-color: rgba(88, 166, 255, 0.1);
                    border: 1px solid rgba(88, 166, 255, 0.4);
                    border-radius: 8px;
                    margin: 8px 16px;
                }
            """)
            self.confirm_btn.setStyleSheet("""
                QPushButton {
                    background-color: #238636;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 6px 12px;
                    font-weight: bold;
                }
                QPushButton:hover { background-color: #2ea043; }
            """)
            
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #21262d;
                color: #c9d1d9;
                border: 1px solid #30363d;
                border-radius: 6px;
                padding: 6px 12px;
            }
            QPushButton:hover { background-color: #30363d; }
        """)
            
        self.preview_frame.show()

    def cancel_action(self):
        self.pending_action = None
        self.preview_frame.hide()
        self.add_message("Action cancelled.", False, icon_name="x", icon_color="#8b949e")

    def confirm_action(self, _, action: AIAction = None):
        action_to_run = action or self.pending_action
        if not action_to_run:
            return
            
        self.pending_action = None
        self.preview_frame.hide()
        
        try:
            self.action_confirmed.emit(action_to_run)
            self.add_message("Action executed successfully.", False, icon_name="check-circle", icon_color="#3fb950")
        except Exception as e:
            self.add_message(f"Failed to execute action: {e}", False, icon_name="x", icon_color="#f85149")
