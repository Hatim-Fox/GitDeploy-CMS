from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QListWidget, QListWidgetItem,
    QMessageBox, QCheckBox, QFrame, QApplication
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QColor
from core.content_manager import ContentManager
from ui import icons

ICON_SIZE = QSize(14, 14)


class CommitDialog(QDialog):
    def __init__(self, content_manager: ContentManager, vercel_hook: str = None, parent=None):
        super().__init__(parent)
        self.content_manager = content_manager
        self.vercel_hook = vercel_hook
        self.setWindowTitle("Commit & Push Changes")
        self.setFixedWidth(500)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Header row with icon
        header_row = QHBoxLayout()
        header_row.setSpacing(10)
        icon_lbl = QLabel()
        icon_lbl.setPixmap(icons.icon("git-commit", "#58a6ff", 22).pixmap(22, 22))
        title = QLabel("Commit & Push Changes")
        title.setStyleSheet(
            "font-size:16px; font-weight:700; color:#f0f6fc; background:transparent;"
        )
        header_row.addWidget(icon_lbl)
        header_row.addWidget(title)
        header_row.addStretch()
        layout.addLayout(header_row)

        subtitle = QLabel("The following files will be committed to GitHub:")
        subtitle.setStyleSheet("color:#8b949e; background:transparent;")
        layout.addWidget(subtitle)

        # Changes list
        self.changes_list = QListWidget()
        self.changes_list.setFixedHeight(140)
        self.changes_list.setStyleSheet(
            "font-family:'Cascadia Code','Consolas',monospace; font-size:12px;"
        )
        for path in self.content_manager.modified_files:
            item = QListWidgetItem(
                icons.icon("file-text", "#3fb950"), f"  modified   {path}"
            )
            item.setForeground(QColor("#3fb950"))
            self.changes_list.addItem(item)
        for path in self.content_manager.new_images:
            item = QListWidgetItem(
                icons.icon("image", "#58a6ff"), f"  new file   {path}"
            )
            item.setForeground(QColor("#58a6ff"))
            self.changes_list.addItem(item)
        layout.addWidget(self.changes_list)

        # Commit message
        msg_lbl = QLabel("Commit Message")
        msg_lbl.setStyleSheet("color:#8b949e; font-size:12px; font-weight:600; background:transparent;")
        layout.addWidget(msg_lbl)

        self.message_input = QLineEdit()
        self.message_input.setText("Update content via GitDeploy CMS")
        layout.addWidget(self.message_input)

        # Vercel
        self.deploy_checkbox = QCheckBox("  Trigger Vercel deploy after commit")
        self.deploy_checkbox.setIcon(icons.icon("upload-cloud", "#c9d1d9"))
        if self.vercel_hook:
            self.deploy_checkbox.setChecked(True)
        else:
            self.deploy_checkbox.setEnabled(False)
            self.deploy_checkbox.setText("  Trigger Vercel deploy (no hook configured)")
        layout.addWidget(self.deploy_checkbox)

        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color:#21262d;")
        layout.addWidget(line)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)

        self.commit_btn = QPushButton("Commit & Push")
        self.commit_btn.setObjectName("primary_btn")
        self.commit_btn.setIcon(icons.icon("git-commit", "#ffffff"))
        self.commit_btn.setIconSize(ICON_SIZE)
        self.commit_btn.clicked.connect(self.accept_data)

        btn_row.addStretch()
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(self.commit_btn)
        layout.addLayout(btn_row)

    def accept_data(self):
        msg = self.message_input.text().strip()
        if not msg:
            QMessageBox.warning(self, "Empty Message", "Commit message cannot be empty.")
            return
        try:
            self.commit_btn.setEnabled(False)
            self.commit_btn.setText("Committing… Please wait...")
            QApplication.processEvents()

            commit_sha = self.content_manager.commit_changes(msg)

            if self.deploy_checkbox.isChecked() and self.vercel_hook:
                from core.vercel_client import VercelClient
                VercelClient.trigger_deploy(self.vercel_hook)
                QMessageBox.information(self, "Success",
                    f"Commit successful!\nSHA: {commit_sha[:7]}\nVercel deploy triggered.")
            else:
                QMessageBox.information(self, "Success",
                    f"Commit successful!\nSHA: {commit_sha[:7]}")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Commit Failed", f"Failed to commit:\n\n{e}")
            self.commit_btn.setEnabled(True)
            self.commit_btn.setText("Commit & Push")
