from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QCheckBox, QMessageBox, QFrame, QFormLayout
)
from PySide6.QtCore import Qt, QThread, Signal
from ui import icons
from core.ai_config import AIConfig, PROVIDER_LOCAL, PROVIDER_OPENAI, PROVIDER_GEMINI
from core.ai_providers import create_provider

class TestWorker(QThread):
    finished = Signal(bool, str)
    
    def __init__(self, config):
        super().__init__()
        self.config = config
        
    def run(self):
        try:
            provider = create_provider(self.config)
            success, msg = provider.test_connection()
            self.finished.emit(success, msg)
        except Exception as e:
            self.finished.emit(False, str(e))

class AISettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("AI Settings")
        self.resize(450, 420)
        
        self.config = AIConfig.load()
        self.setup_ui()
        self.load_config()
        self.on_provider_changed()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # Header
        header_layout = QHBoxLayout()
        icon_lbl = QLabel()
        icon_lbl.setPixmap(icons.icon("robot", "#a371f7", 24).pixmap(24, 24))
        title_lbl = QLabel("AI Assistant Configuration")
        title_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #f0f6fc;")
        header_layout.addWidget(icon_lbl)
        header_layout.addWidget(title_lbl)
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setStyleSheet("color: #30363d;")
        layout.addWidget(div)
        
        # Form
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        self.provider_cb = QComboBox()
        self.provider_cb.addItem("Local AI (LM Studio / Ollama / Local API)", PROVIDER_LOCAL)
        self.provider_cb.addItem("OpenAI / Groq / Compatible API", PROVIDER_OPENAI)
        self.provider_cb.addItem("Google Gemini API", PROVIDER_GEMINI)
        self.provider_cb.currentIndexChanged.connect(self.on_provider_changed)
        form_layout.addRow("Provider:", self.provider_cb)
        
        self.base_url_edit = QLineEdit()
        self.base_url_edit.setPlaceholderText("http://127.0.0.1:5050 or http://127.0.0.1:1234")
        form_layout.addRow("Base URL:", self.base_url_edit)
        
        self.api_key_edit = QLineEdit()
        self.api_key_edit.setEchoMode(QLineEdit.Password)
        self.api_key_edit.setPlaceholderText("sk-...")
        form_layout.addRow("API Key:", self.api_key_edit)
        
        self.model_edit = QLineEdit()
        self.model_edit.setPlaceholderText("e.g. gpt-4o-mini or gemini-1.5-flash")
        form_layout.addRow("Model:", self.model_edit)
        
        layout.addLayout(form_layout)
        
        # Auto confirm
        self.auto_confirm_cb = QCheckBox("Auto-confirm safe operations (add item only)")
        self.auto_confirm_cb.setStyleSheet("color: #8b949e;")
        layout.addWidget(self.auto_confirm_cb)
        
        layout.addStretch()
        
        # Test Connection button
        self.test_btn = QPushButton("Test Connection")
        self.test_btn.setIcon(icons.icon("check-circle", "#58a6ff"))
        self.test_btn.clicked.connect(self.test_connection)
        layout.addWidget(self.test_btn)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Save Settings")
        save_btn.setObjectName("primary_btn")
        save_btn.clicked.connect(self.save_config)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)

    def load_config(self):
        idx = self.provider_cb.findData(self.config.provider_type)
        if idx >= 0:
            self.provider_cb.setCurrentIndex(idx)
        
        self.base_url_edit.setText(self.config.base_url)
        self.api_key_edit.setText(self.config.api_key)
        self.model_edit.setText(self.config.model)
        self.auto_confirm_cb.setChecked(self.config.auto_confirm_safe)

    def on_provider_changed(self):
        provider = self.provider_cb.currentData()
        if provider == PROVIDER_LOCAL:
            self.base_url_edit.setEnabled(True)
            if not self.base_url_edit.text():
                self.base_url_edit.setText("http://127.0.0.1:5050")
            self.api_key_edit.setEnabled(False)
            self.api_key_edit.clear()
            self.model_edit.setEnabled(True)
            self.model_edit.setPlaceholderText("Optional (e.g. local-model or llama3)")
            
        elif provider == PROVIDER_OPENAI:
            self.base_url_edit.setEnabled(True)
            if not self.base_url_edit.text() or "5050" in self.base_url_edit.text():
                self.base_url_edit.setText("https://api.openai.com")
            self.api_key_edit.setEnabled(True)
            self.model_edit.setEnabled(True)
            if not self.model_edit.text():
                self.model_edit.setText("gpt-4o-mini")
                
        elif provider == PROVIDER_GEMINI:
            self.base_url_edit.setEnabled(False)
            self.base_url_edit.clear()
            self.api_key_edit.setEnabled(True)
            self.model_edit.setEnabled(True)
            if not self.model_edit.text():
                self.model_edit.setText("gemini-1.5-flash")

    def _update_config_from_ui(self):
        self.config.provider_type = self.provider_cb.currentData()
        self.config.base_url = self.base_url_edit.text().strip()
        self.config.api_key = self.api_key_edit.text().strip()
        self.config.model = self.model_edit.text().strip()
        self.config.auto_confirm_safe = self.auto_confirm_cb.isChecked()

    def test_connection(self):
        self._update_config_from_ui()
        self.test_btn.setEnabled(False)
        self.test_btn.setText("Testing...")
        
        self.test_worker = TestWorker(self.config)
        self.test_worker.finished.connect(self.on_test_finished)
        self.test_worker.start()

    def on_test_finished(self, success, msg):
        self.test_btn.setEnabled(True)
        self.test_btn.setText("Test Connection")
        if success:
            QMessageBox.information(self, "Connection Test", msg)
        else:
            QMessageBox.warning(self, "Connection Test Failed", msg)

    def save_config(self):
        self._update_config_from_ui()
        self.config.save()
        self.accept()
