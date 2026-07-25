from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QFormLayout, QFrame
)
from PySide6.QtCore import Qt
from core.project_manager import Project


class ProjectSetupDialog(QDialog):
    def __init__(self, parent=None, project: Project = None):
        super().__init__(parent)
        self.project = project
        self.setWindowTitle("Add Project" if not project else "Edit Project")
        self.setFixedWidth(460)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # Header
        title = QLabel("Add GitHub Project" if not project else "Edit Project")
        title.setStyleSheet("font-size: 16px; font-weight: 700; color: #f0f6fc; background: transparent;")
        subtitle = QLabel("Connect a repository that has a .gitcms/schema.json file.")
        subtitle.setStyleSheet("color: #8b949e; background: transparent;")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #21262d;")
        layout.addWidget(line)

        # Form
        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignRight)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("My Portfolio")

        self.repo_input = QLineEdit()
        self.repo_input.setPlaceholderText("username/repository")

        self.branch_input = QLineEdit()
        self.branch_input.setText("main")

        self.token_input = QLineEdit()
        self.token_input.setEchoMode(QLineEdit.Password)
        self.token_input.setPlaceholderText("ghp_xxxxxxxxxxxxxxxxxxxx")

        self.vercel_input = QLineEdit()
        self.vercel_input.setPlaceholderText("https://api.vercel.com/v1/integrations/deploy/…  (optional)")

        self.preview_input = QLineEdit()
        self.preview_input.setPlaceholderText("https://my-site.vercel.app  (optional)")

        def label(text):
            lbl = QLabel(text)
            lbl.setStyleSheet("color: #8b949e; background: transparent;")
            return lbl

        form.addRow(label("Project Name"), self.name_input)
        form.addRow(label("GitHub Repo"), self.repo_input)
        form.addRow(label("Branch"), self.branch_input)
        form.addRow(label("GitHub Token"), self.token_input)
        form.addRow(label("Vercel Hook"), self.vercel_input)
        form.addRow(label("Preview URL"), self.preview_input)

        layout.addLayout(form)

        # Populate if editing
        if self.project:
            self.name_input.setText(self.project.name)
            self.repo_input.setText(self.project.repo)
            self.branch_input.setText(self.project.branch)
            self.token_input.setText(self.project.github_token)
            if self.project.vercel_deploy_hook:
                self.vercel_input.setText(self.project.vercel_deploy_hook)
            if self.project.preview_url:
                self.preview_input.setText(self.project.preview_url)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)

        self.save_btn = QPushButton("Save Project")
        self.save_btn.setObjectName("primary_btn")
        self.save_btn.clicked.connect(self.accept_data)

        btn_row.addStretch()
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(self.save_btn)
        layout.addLayout(btn_row)

    def accept_data(self):
        name = self.name_input.text().strip()
        repo = self.repo_input.text().strip()
        branch = self.branch_input.text().strip()
        token = self.token_input.text().strip()
        vercel = self.vercel_input.text().strip()
        preview = self.preview_input.text().strip()

        if not name or not repo or not branch or not token:
            QMessageBox.warning(self, "Missing Fields", "Name, Repo, Branch, and Token are required.")
            return

        if self.project:
            self.project.name = name
            self.project.repo = repo
            self.project.branch = branch
            self.project.github_token = token
            self.project.vercel_deploy_hook = vercel or None
            self.project.preview_url = preview or None
        else:
            self.project = Project(
                name=name,
                repo=repo,
                branch=branch,
                github_token=token,
                vercel_deploy_hook=vercel or None,
                preview_url=preview or None
            )
        self.accept()

    def get_project(self) -> Project:
        return self.project
