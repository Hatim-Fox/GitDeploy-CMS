from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QListWidgetItem, QPushButton, QTabWidget,
    QMessageBox, QLabel, QFrame, QSplitter
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont
import webbrowser

from core.config import APP_VERSION
from core.project_manager import ProjectManager
from core.github_client import GithubClient
from core.content_manager import ContentManager
from ui.project_setup import ProjectSetupDialog
from ui.dynamic_form import DynamicForm
from ui.commit_dialog import CommitDialog
from ui.history_dialog import HistoryDialog
from ui.ai_panel import AIPanel
from ui.widgets import HoverIconButton
from ui import icons

ICON_SIZE = QSize(15, 15)
ICON_COLOR_MUTED  = "#8b949e"
ICON_COLOR_NORMAL = "#c9d1d9"
ICON_COLOR_GREEN  = "#3fb950"
ICON_COLOR_RED    = "#f85149"


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"GitDeploy CMS v{APP_VERSION}")
        self.resize(1100, 720)
        self.setMinimumSize(800, 560)

        self.project_manager = ProjectManager()
        self.current_content_manager = None
        self.current_project = None

        self.setup_ui()
        self.refresh_project_list()

    # ── UI Construction ───────────────────────────────────────────────────────

    def setup_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ── Sidebar ──────────────────────────────────────────────────────────
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # Logo bar
        logo_bar = QFrame()
        logo_bar.setFixedHeight(56)
        logo_bar.setStyleSheet("background:#010409; border-bottom:1px solid #21262d;")
        logo_layout = QHBoxLayout(logo_bar)
        logo_layout.setContentsMargins(14, 0, 14, 0)
        logo_layout.setSpacing(10)

        logo_icon = QLabel()
        logo_icon.setPixmap(icons.icon("layers", "#58a6ff", 20).pixmap(20, 20))
        logo_lbl = QLabel("GitDeploy CMS")
        logo_lbl.setStyleSheet(
            "font-size:14px; font-weight:700; color:#f0f6fc; background:transparent;"
        )
        logo_layout.addWidget(logo_icon)
        logo_layout.addWidget(logo_lbl)
        logo_layout.addStretch()
        version_lbl = QLabel(f"v{APP_VERSION}")
        version_lbl.setStyleSheet(
            "font-size:11px; color:#8b949e; background:transparent;"
        )
        logo_layout.addWidget(version_lbl)
        sidebar_layout.addWidget(logo_bar)

        # Section header
        projects_label = QLabel("  PROJECTS")
        projects_label.setObjectName("section_label")
        projects_label.setContentsMargins(16, 16, 16, 8)
        sidebar_layout.addWidget(projects_label)

        # Project list
        self.project_list = QListWidget()
        self.project_list.setObjectName("project_list")
        self.project_list.currentRowChanged.connect(self.on_project_row_changed)
        sidebar_layout.addWidget(self.project_list)

        # Add project button
        add_btn = QPushButton("Add Project")
        add_btn.setObjectName("add_btn")
        add_btn.setFixedHeight(38)
        add_btn.setIcon(icons.icon("plus-circle", "#58a6ff"))
        add_btn.setIconSize(ICON_SIZE)
        add_btn.clicked.connect(self.add_project)
        ab_wrapper = QWidget()
        ab_wrapper.setStyleSheet("background:transparent;")
        ab_layout = QVBoxLayout(ab_wrapper)
        ab_layout.setContentsMargins(8, 4, 8, 12)
        ab_layout.addWidget(add_btn)
        sidebar_layout.addWidget(ab_wrapper)

        root_layout.addWidget(sidebar)

        # ── Main content ─────────────────────────────────────────────────────
        content_frame = QFrame()
        content_frame.setObjectName("content_area")
        content_layout = QVBoxLayout(content_frame)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Header bar
        header = QFrame()
        header.setObjectName("header_bar")
        header.setFixedHeight(56)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(20, 0, 16, 0)
        hl.setSpacing(6)

        self.project_title_lbl = QLabel("Select a project")
        self.project_title_lbl.setObjectName("title_label")
        hl.addWidget(self.project_title_lbl)
        hl.addStretch()

        # Quick-action ghost buttons
        self.live_btn = HoverIconButton(
            "Live",
            normal_icon=icons.icon("globe", ICON_COLOR_MUTED),
            hover_icon=icons.icon("globe", "#58a6ff"),
        )
        self.live_btn.setObjectName("ghost_btn")
        self.live_btn.setIconSize(ICON_SIZE)
        self.live_btn.clicked.connect(self.open_live_website)
        self.live_btn.setEnabled(False)
        self.live_btn.setToolTip("Open live website")
        hl.addWidget(self.live_btn)

        self.repo_btn = HoverIconButton(
            "Repo",
            normal_icon=icons.icon("github", ICON_COLOR_MUTED),
            hover_icon=icons.icon("github", "#58a6ff"),
        )
        self.repo_btn.setObjectName("ghost_btn")
        self.repo_btn.setIconSize(ICON_SIZE)
        self.repo_btn.clicked.connect(self.open_repository)
        self.repo_btn.setEnabled(False)
        self.repo_btn.setToolTip("Open GitHub repository")
        hl.addWidget(self.repo_btn)

        self.history_btn = HoverIconButton(
            "History",
            normal_icon=icons.icon("clock", ICON_COLOR_MUTED),
            hover_icon=icons.icon("clock", "#58a6ff"),
        )
        self.history_btn.setObjectName("ghost_btn")
        self.history_btn.setIconSize(ICON_SIZE)
        self.history_btn.clicked.connect(self.show_history_dialog)
        self.history_btn.setEnabled(False)
        self.history_btn.setToolTip("View commit history & rollback")
        hl.addWidget(self.history_btn)

        # Vertical separator
        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setStyleSheet("color:#21262d; max-height:24px;")
        hl.addWidget(sep)

        self.edit_project_btn = QPushButton("Edit")
        self.edit_project_btn.setIcon(icons.icon("edit", ICON_COLOR_NORMAL))
        self.edit_project_btn.setIconSize(ICON_SIZE)
        self.edit_project_btn.clicked.connect(self.edit_project)
        self.edit_project_btn.setEnabled(False)
        hl.addWidget(self.edit_project_btn)

        self.ai_btn = QPushButton(" AI")
        self.ai_btn.setIcon(icons.icon("robot", "#a371f7"))
        self.ai_btn.setIconSize(ICON_SIZE)
        self.ai_btn.clicked.connect(self.toggle_ai_panel)
        self.ai_btn.setEnabled(False)
        hl.addWidget(self.ai_btn)

        self.delete_project_btn = QPushButton("Delete")
        self.delete_project_btn.setObjectName("danger_btn")
        self.delete_project_btn.setIcon(icons.icon("trash", "#ffffff"))
        self.delete_project_btn.setIconSize(ICON_SIZE)
        self.delete_project_btn.clicked.connect(self.delete_project)
        self.delete_project_btn.setEnabled(False)
        hl.addWidget(self.delete_project_btn)

        self.commit_btn = QPushButton("Commit & Push")
        self.commit_btn.setObjectName("primary_btn")
        self.commit_btn.setIcon(icons.icon("git-commit", "#ffffff"))
        self.commit_btn.setIconSize(ICON_SIZE)
        self.commit_btn.clicked.connect(self.show_commit_dialog)
        self.commit_btn.setEnabled(False)
        hl.addWidget(self.commit_btn)

        content_layout.addWidget(header)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        content_layout.addWidget(self.tabs)

        root_layout.addWidget(content_frame)

        # ── AI Panel ─────────────────────────────────────────────────────────
        self.ai_panel = AIPanel(self)
        self.ai_panel.hide()
        self.ai_panel.action_confirmed.connect(self.on_ai_action_confirmed)
        self.ai_panel.close_requested.connect(self.toggle_ai_panel)
        root_layout.addWidget(self.ai_panel)

        # Status bar
        self.status_label = QLabel("Ready")
        self.statusBar().addWidget(self.status_label)

    # ── Project list ─────────────────────────────────────────────────────────

    def refresh_project_list(self):
        self.project_list.blockSignals(True)
        self.project_list.clear()
        for p in self.project_manager.projects:
            item = QListWidgetItem(
                icons.icon("chevron-right", "#484f58"), f"  {p.name}"
            )
            item.setData(Qt.UserRole, p.id)
            self.project_list.addItem(item)
        self.project_list.blockSignals(False)

        if self.current_project:
            for i in range(self.project_list.count()):
                if self.project_list.item(i).data(Qt.UserRole) == self.current_project.id:
                    self.project_list.setCurrentRow(i)
                    break
        elif self.project_list.count() > 0:
            # Auto-select the first project on first load
            self.project_list.setCurrentRow(0)

    def on_project_row_changed(self, row):
        if row < 0:
            self._clear_project_ui()
            return
        project_id = self.project_list.item(row).data(Qt.UserRole)
        self.current_project = self.project_manager.get_project(project_id)
        self._update_controls(True)
        self.load_project_content()

    def _clear_project_ui(self):
        self.current_project = None
        self.current_content_manager = None
        self.tabs.clear()
        self.project_title_lbl.setText("Select a project")
        self._update_controls(False)
        self.status_label.setText("Select a project.")

    def _update_controls(self, enabled: bool):
        has_preview = enabled and self.current_project and self.current_project.preview_url
        self.live_btn.setEnabled(bool(has_preview))
        self.repo_btn.setEnabled(enabled)
        self.history_btn.setEnabled(enabled)
        self.edit_project_btn.setEnabled(enabled)
        self.delete_project_btn.setEnabled(enabled)
        self.ai_btn.setEnabled(enabled)
        if not enabled:
            self.ai_panel.hide()

    def toggle_ai_panel(self):
        if self.ai_panel.isHidden():
            self.ai_panel.show()
            if not self.isMaximized():
                self.resize(self.width() + self.ai_panel.width(), self.height())
        else:
            self.ai_panel.hide()
            if not self.isMaximized():
                self.resize(self.width() - self.ai_panel.width(), self.height())

    def on_ai_action_confirmed(self, action):
        target_form = None
        target_idx = -1
        
        # 1. Try to find the form matching action.collection_name
        for i in range(self.tabs.count()):
            form = self.tabs.widget(i)
            if form.schema.name == action.collection_name:
                target_form = form
                target_idx = i
                break
                
        # 2. Fallback to active tab if not found
        if not target_form:
            target_idx = self.tabs.currentIndex()
            if target_idx >= 0:
                target_form = self.tabs.widget(target_idx)
                
        if target_form:
            # Switch to the correct tab so the user sees the changes
            if self.tabs.currentIndex() != target_idx:
                self.tabs.setCurrentIndex(target_idx)
                
            target_form.apply_ai_action(action)
            self.update_pending_ui()

    # ── CRUD ─────────────────────────────────────────────────────────────────

    def add_project(self):
        dialog = ProjectSetupDialog(self)
        if dialog.exec_():
            project = dialog.get_project()
            self.project_manager.add_project(project)
            self.refresh_project_list()
            for i in range(self.project_list.count()):
                if self.project_list.item(i).data(Qt.UserRole) == project.id:
                    self.project_list.setCurrentRow(i)
                    break

    def edit_project(self):
        if not self.current_project:
            return
        dialog = ProjectSetupDialog(self, self.current_project)
        if dialog.exec_():
            self.project_manager.update_project(dialog.get_project())
            self.refresh_project_list()

    def delete_project(self):
        if not self.current_project:
            return
        reply = QMessageBox.question(
            self, "Delete Project",
            f"Delete <b>{self.current_project.name}</b>?<br>"
            "This only removes it from the app — nothing is deleted on GitHub.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.project_manager.delete_project(self.current_project.id)
            self.current_project = None
            self.current_content_manager = None
            self.refresh_project_list()
            self._clear_project_ui()

    # ── Navigation ───────────────────────────────────────────────────────────

    def open_live_website(self):
        if self.current_project and self.current_project.preview_url:
            webbrowser.open(self.current_project.preview_url)

    def open_repository(self):
        if self.current_project and self.current_project.repo:
            webbrowser.open(f"https://github.com/{self.current_project.repo}")

    def show_history_dialog(self):
        if not self.current_content_manager:
            return
        dialog = HistoryDialog(self.current_content_manager.github, self)
        if dialog.exec_():
            self.load_project_content()

    # ── Content loading ───────────────────────────────────────────────────────

    def _make_wrapped_save(self, fn):
        def wrapped(*args, **kwargs):
            fn(*args, **kwargs)
            self.update_pending_ui()
        return wrapped

    def load_project_content(self):
        self.project_title_lbl.setText(self.current_project.name)
        self.status_label.setText(f"Loading {self.current_project.name}…")
        self.tabs.clear()

        try:
            github_client = GithubClient(
                token=self.current_project.github_token,
                repo_name=self.current_project.repo,
                branch=self.current_project.branch
            )
            self.current_content_manager = ContentManager(github_client)
            schema = self.current_content_manager.fetch_schema()

            for coll in schema.collections:
                content = self.current_content_manager.get_collection_content(coll.file)
                form = DynamicForm(coll, content, self.current_content_manager)
                form.save_object     = self._make_wrapped_save(form.save_object)
                form.save_array_item = self._make_wrapped_save(form.save_array_item)
                form.delete_item     = self._make_wrapped_save(form.delete_item)
                self.tabs.addTab(form, coll.name)

            self.update_pending_ui()
            if self.tabs.count() > 0:
                self.tabs.setCurrentIndex(0)  # Always select first tab explicitly
            self.status_label.setText(f"Loaded — {self.current_project.name}")
        except Exception as e:
            QMessageBox.critical(self, "Error Loading Project", str(e))
            self.status_label.setText("Error loading project.")
            self.current_content_manager = None
            self.commit_btn.setEnabled(False)

    # ── Commit ────────────────────────────────────────────────────────────────

    def show_commit_dialog(self):
        if not self.current_content_manager or not self.current_content_manager.has_pending_changes():
            QMessageBox.information(self, "No Changes", "There are no pending changes to commit.")
            return
        dialog = CommitDialog(
            content_manager=self.current_content_manager,
            vercel_hook=self.current_project.vercel_deploy_hook,
            parent=self
        )
        if dialog.exec_():
            self.load_project_content()

    def update_pending_ui(self):
        if not self.current_content_manager:
            self.commit_btn.setEnabled(False)
            self.commit_btn.setText("Commit & Push")
            return

        pending = (len(self.current_content_manager.modified_files)
                   + len(self.current_content_manager.new_images))
        if pending > 0:
            self.commit_btn.setEnabled(True)
            self.commit_btn.setText(f"Commit ({pending})")
        else:
            self.commit_btn.setEnabled(False)
            self.commit_btn.setText("Commit")
