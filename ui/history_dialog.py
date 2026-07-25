from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QListWidget, QListWidgetItem, QMessageBox, QFrame
)
from PySide6.QtCore import Qt, QSize
from core.github_client import GithubClient
from ui import icons

ICON_SIZE = QSize(14, 14)


class HistoryDialog(QDialog):
    def __init__(self, github_client: GithubClient, parent=None):
        super().__init__(parent)
        self.github = github_client
        self.setWindowTitle("Commit History & Rollback")
        self.setFixedWidth(660)
        self.resize(660, 500)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Header row with icon
        header_row = QHBoxLayout()
        header_row.setSpacing(10)
        icon_lbl = QLabel()
        icon_lbl.setPixmap(icons.icon("clock", "#58a6ff", 22).pixmap(22, 22))
        title = QLabel("Commit History")
        title.setStyleSheet(
            "font-size:16px; font-weight:700; color:#f0f6fc; background:transparent;"
        )
        header_row.addWidget(icon_lbl)
        header_row.addWidget(title)
        header_row.addStretch()
        layout.addLayout(header_row)

        subtitle = QLabel("Select a past commit to restore the project to that state.")
        subtitle.setStyleSheet("color:#8b949e; background:transparent;")
        layout.addWidget(subtitle)

        # Warning banner
        warn_frame = QFrame()
        warn_frame.setObjectName("warn_frame")
        warn_frame.setStyleSheet(
            "#warn_frame { background-color:#3d2b00; border:1px solid #9e6a03; border-radius:6px; }"
        )
        warn_layout = QHBoxLayout(warn_frame)
        warn_layout.setContentsMargins(12, 10, 12, 10)
        warn_layout.setSpacing(10)

        warn_icon = QLabel()
        warn_icon.setPixmap(icons.icon("alert-triangle", "#d29922", 16).pixmap(16, 16))
        warn_icon.setStyleSheet("background:transparent;")

        warn_text = QLabel(
            "Rollback creates a new commit — it does not rewrite history."
        )
        warn_text.setStyleSheet("color:#d29922; background:transparent;")
        warn_text.setWordWrap(True)

        warn_layout.addWidget(warn_icon)
        warn_layout.addWidget(warn_text, 1)
        layout.addWidget(warn_frame)

        # Commit list
        self.commits_list = QListWidget()
        self.commits_list.setStyleSheet(
            "font-family:'Cascadia Code','Consolas',monospace; font-size:12px;"
        )
        layout.addWidget(self.commits_list)

        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color:#21262d;")
        layout.addWidget(line)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        cancel_btn = QPushButton("Close")
        cancel_btn.clicked.connect(self.reject)

        self.restore_btn = QPushButton("Rollback to Selected")
        self.restore_btn.setObjectName("danger_btn")
        self.restore_btn.setIcon(icons.icon("rotate-ccw", "#ffffff"))
        self.restore_btn.setIconSize(ICON_SIZE)
        self.restore_btn.setEnabled(False)
        self.restore_btn.clicked.connect(self.restore_commit)

        btn_row.addStretch()
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(self.restore_btn)
        layout.addLayout(btn_row)

        self.commits_list.itemSelectionChanged.connect(self.on_selection_changed)
        self.commits_data = []
        self.load_commits()

    def load_commits(self):
        try:
            self.commits_data = self.github.get_commits(limit=20)
            for idx, c in enumerate(self.commits_data):
                current_tag = "  [current]" if idx == 0 else ""
                text = f"  {c['date']}   {c['sha'][:7]}   {c['message']}{current_tag}"
                ic = icons.icon("check-circle" if idx == 0 else "git-commit",
                                "#3fb950" if idx == 0 else "#484f58")
                item = QListWidgetItem(ic, text)
                if idx == 0:
                    from PySide6.QtGui import QColor
                    item.setForeground(QColor("#3fb950"))
                self.commits_list.addItem(item)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load history:\n\n{e}")
            self.reject()

    def on_selection_changed(self):
        selected = self.commits_list.selectedIndexes()
        self.restore_btn.setEnabled(bool(selected and selected[0].row() > 0))

    def restore_commit(self):
        selected = self.commits_list.selectedIndexes()
        if not selected:
            return
        idx = selected[0].row()
        target = self.commits_data[idx]

        reply = QMessageBox.question(
            self, "Confirm Rollback",
            f"Rollback to:\n\n<b>{target['message']}</b>\n({target['date']})\n\n"
            "A new commit will be created restoring that snapshot.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            try:
                self.restore_btn.setEnabled(False)
                self.restore_btn.setText("Restoring…")
                new_sha = self.github.rollback_to_commit(target["sha"])
                QMessageBox.information(
                    self, "Success",
                    f"Rollback successful!\nNew Commit SHA: {new_sha[:7]}"
                )
                self.accept()
            except Exception as e:
                QMessageBox.critical(self, "Rollback Failed", f"Failed:\n\n{e}")
                self.restore_btn.setEnabled(True)
                self.restore_btn.setText("Rollback to Selected")
