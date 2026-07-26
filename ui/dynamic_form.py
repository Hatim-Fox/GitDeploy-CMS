import uuid
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QTextEdit, QDoubleSpinBox,
    QLabel, QPushButton, QFileDialog, QListWidget, QListWidgetItem,
    QSplitter, QMessageBox, QCheckBox, QFrame, QScrollArea,
    QAbstractItemView
)
from PySide6.QtCore import Qt, QSize
from core.schema_parser import CollectionSchema
from ui import icons
from ui.widgets import HoverIconButton

ICON_SIZE = QSize(14, 14)


class ImagePickerWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.path_edit = QLineEdit()
        self.path_edit.setReadOnly(True)
        self.path_edit.setPlaceholderText("No image selected")

        self.browse_btn = QPushButton("Browse")
        self.browse_btn.setFixedWidth(84)
        self.browse_btn.setIcon(icons.icon("folder", "#c9d1d9"))
        self.browse_btn.setIconSize(ICON_SIZE)
        self.browse_btn.clicked.connect(self.browse_image)

        layout.addWidget(self.path_edit)
        layout.addWidget(self.browse_btn)
        self.local_image_path = None

    def browse_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "",
            "Images (*.png *.jpg *.jpeg *.gif *.svg *.webp)"
        )
        if path:
            self.local_image_path = path
            self.path_edit.setText(path)

    def get_value(self):
        return self.path_edit.text()

    def set_value(self, val):
        self.path_edit.setText(val)
        self.local_image_path = None


class MultipleImagePickerWidget(QWidget):
    def __init__(self, content_manager=None, parent=None):
        super().__init__(parent)
        self.content_manager = content_manager
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        self.list_widget = QListWidget()
        self.list_widget.setMinimumHeight(150)
        self.list_widget.setMaximumHeight(300)
        self.list_widget.setDragDropMode(QAbstractItemView.InternalMove)
        self.list_widget.setSelectionMode(QAbstractItemView.ExtendedSelection)
        layout.addWidget(self.list_widget)

        btn_layout = QHBoxLayout()
        self.add_btn = QPushButton("Add Image")
        self.add_btn.setIcon(icons.icon("plus-circle", "#c9d1d9"))
        self.add_btn.setIconSize(ICON_SIZE)
        self.add_btn.clicked.connect(self.add_image)
        
        self.remove_btn = QPushButton("Remove")
        self.remove_btn.setIcon(icons.icon("trash", "#f85149"))
        self.remove_btn.setIconSize(ICON_SIZE)
        self.remove_btn.clicked.connect(self.remove_image)

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.remove_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

    def add_image(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Select Images", "",
            "Images (*.png *.jpg *.jpeg *.gif *.svg *.webp)"
        )
        for path in paths:
            item = QListWidgetItem(path)
            # Store local path in user data
            item.setData(Qt.UserRole, path)
            self.list_widget.addItem(item)

    def remove_image(self):
        for item in self.list_widget.selectedItems():
            # If the item was loaded from JSON (it's already on GitHub)
            if item.data(Qt.UserRole) is None and self.content_manager:
                # Reconstruct the repo path (assuming it was stripped of 'public')
                repo_path = item.text()
                if repo_path.startswith("/"):
                    repo_path = "public" + repo_path
                self.content_manager.deleted_paths.add(repo_path)
            
            self.list_widget.takeItem(self.list_widget.row(item))

    def get_values(self):
        """Returns a list of dicts: {'path': display_text, 'local': local_path_if_any}"""
        values = []
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            values.append({
                'path': item.text(),
                'local': item.data(Qt.UserRole)
            })
        return values

    def set_values(self, vals):
        self.list_widget.clear()
        if not vals or not isinstance(vals, list):
            return
        for val in vals:
            item = QListWidgetItem(str(val))
            # If it's loaded from JSON, it's not a new local file, so local data is None
            item.setData(Qt.UserRole, None)
            self.list_widget.addItem(item)


class DynamicForm(QWidget):
    def __init__(self, schema: CollectionSchema, data, content_manager, parent=None):
        super().__init__(parent)
        self.schema = schema
        self.data = data
        self.content_manager = content_manager

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        if self.schema.type == "array":
            self.setup_array_ui()
        else:
            self.setup_object_ui()

    # ── Object ────────────────────────────────────────────────────────────────

    def setup_object_ui(self):
        # Scrollable content
        outer = QWidget()
        ol = QVBoxLayout(outer)
        ol.setContentsMargins(24, 20, 24, 20)
        ol.setSpacing(16)

        title_lbl = QLabel(self.schema.name)
        title_lbl.setStyleSheet(
            "font-size:14px; font-weight:600; color:#f0f6fc; background:transparent;"
        )
        ol.addWidget(title_lbl)

        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setStyleSheet("color:#21262d;")
        ol.addWidget(div)

        self.form_widget, self.field_widgets = self._create_form_for_item(self.data)
        ol.addWidget(self.form_widget)
        ol.addStretch()

        # Wrap in scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(outer)

        # Save button sits outside the scroll area (always visible)
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        save_btn = QPushButton("Save Changes")
        save_btn.setObjectName("primary_btn")
        save_btn.setFixedWidth(150)
        save_btn.setIcon(icons.icon("save", "#ffffff"))
        save_btn.setIconSize(ICON_SIZE)
        save_btn.clicked.connect(self.save_object)
        btn_row.addWidget(save_btn)

        btn_container = QWidget()
        btn_container.setStyleSheet("border-top:1px solid #21262d;")
        bc_layout = QHBoxLayout(btn_container)
        bc_layout.setContentsMargins(16, 10, 16, 10)
        bc_layout.addStretch()
        bc_layout.addWidget(save_btn)

        self.layout.addWidget(scroll)
        self.layout.addWidget(btn_container)

    # ── Array ─────────────────────────────────────────────────────────────────

    def setup_array_ui(self):
        splitter = QSplitter(Qt.Horizontal)

        # Left panel
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 0, 0)
        ll.setSpacing(0)

        list_header = QFrame()
        list_header.setStyleSheet("background:#010409; border-bottom:1px solid #21262d;")
        lh = QHBoxLayout(list_header)
        lh.setContentsMargins(12, 8, 8, 8)

        list_title = QLabel("Items")
        list_title.setStyleSheet("font-weight:600; color:#c9d1d9; background:transparent;")

        lh.addWidget(list_title)
        lh.addStretch()
        ll.addWidget(list_header)

        self.list_widget = QListWidget()
        self.list_widget.setObjectName("project_list")
        # Do NOT connect signal yet — state vars not initialized
        ll.addWidget(self.list_widget)

        # Add new item button — full width, clearly visible
        add_btn = QPushButton("  New Item")
        add_btn.setObjectName("add_btn")
        add_btn.setIcon(icons.icon("plus-circle", "#58a6ff"))
        add_btn.setIconSize(ICON_SIZE)
        add_btn.clicked.connect(self.add_item)
        add_btn_wrapper = QWidget()
        add_btn_wrapper.setStyleSheet("background:transparent;")
        abw_layout = QVBoxLayout(add_btn_wrapper)
        abw_layout.setContentsMargins(8, 6, 8, 4)
        abw_layout.addWidget(add_btn)
        ll.addWidget(add_btn_wrapper)

        del_btn = HoverIconButton(
            "  Delete Selected",
            normal_icon=icons.icon("trash", "#f85149"),
            hover_icon=icons.icon("trash", "#ffffff"),
        )
        del_btn.setIconSize(ICON_SIZE)
        del_btn.setStyleSheet(
            "QPushButton { color:#f85149; background:#21262d; border:1px solid #30363d; border-radius:6px; padding:6px 8px; text-align:left; }"
            "QPushButton:hover { background-color:#da3633; color:#ffffff; border-color:#f85149; }"
            "QPushButton:pressed { background-color:#b91c1c; }"
        )
        del_btn.clicked.connect(self.delete_item)
        del_btn_wrapper = QWidget()
        del_btn_wrapper.setStyleSheet("background:transparent;")
        dbw_layout = QVBoxLayout(del_btn_wrapper)
        dbw_layout.setContentsMargins(8, 0, 8, 8)
        dbw_layout.addWidget(del_btn)
        ll.addWidget(del_btn_wrapper)

        # Right panel — scrollable content area
        self.right_scroll_content = QWidget()
        self.right_layout = QVBoxLayout(self.right_scroll_content)
        self.right_layout.setContentsMargins(24, 20, 24, 20)
        self.right_layout.setSpacing(12)

        self.current_form_widget = None
        self.field_widgets = {}
        self.current_item_index = -1
        self._item_title_lbl = None

        # Now that state vars exist, populate list and connect signal
        self.refresh_list()
        self.list_widget.currentRowChanged.connect(self.on_item_selected)

        self.empty_lbl = QLabel("Select an item from the list to edit it")
        self.empty_lbl.setAlignment(Qt.AlignCenter)
        self.empty_lbl.setStyleSheet(
            "color:#484f58; font-size:13px; background:transparent;"
        )
        self.right_layout.addStretch()
        self.right_layout.addWidget(self.empty_lbl)
        self.right_layout.addStretch()

        # Scroll area wrapping the right content
        self.right_scroll = QScrollArea()
        self.right_scroll.setWidgetResizable(True)
        self.right_scroll.setFrameShape(QFrame.NoFrame)
        self.right_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.right_scroll.setWidget(self.right_scroll_content)

        # Save button — fixed at bottom, outside scroll
        self.save_btn = QPushButton("Save Item")
        self.save_btn.setObjectName("primary_btn")
        self.save_btn.setFixedWidth(140)
        self.save_btn.setIcon(icons.icon("save", "#ffffff"))
        self.save_btn.setIconSize(ICON_SIZE)
        self.save_btn.clicked.connect(self.save_array_item)
        self.save_btn.setEnabled(False)
        self.save_btn.setVisible(False)

        self.right_save_bar = QWidget()
        self.right_save_bar.setStyleSheet("border-top:1px solid #21262d;")
        self.right_save_bar.setVisible(False)
        rsb_layout = QHBoxLayout(self.right_save_bar)
        rsb_layout.setContentsMargins(16, 10, 16, 10)
        rsb_layout.addStretch()
        rsb_layout.addWidget(self.save_btn)

        # Container holding scroll + save bar
        self.right_widget = QWidget()
        rw_layout = QVBoxLayout(self.right_widget)
        rw_layout.setContentsMargins(0, 0, 0, 0)
        rw_layout.setSpacing(0)
        rw_layout.addWidget(self.right_scroll)
        rw_layout.addWidget(self.right_save_bar)

        splitter.addWidget(left)
        splitter.addWidget(self.right_widget)
        splitter.setSizes([220, 600])

        self.layout.addWidget(splitter)

        # Load first item content immediately without waiting for a click
        if self.data:
            self.on_item_selected(0)

    def refresh_list(self):
        current_row = self.list_widget.currentRow()
        self.list_widget.blockSignals(True)
        self.list_widget.clear()
        for item in self.data:
            label = (item.get("title") or item.get("name")
                     or item.get(self.schema.id_field) or "Unnamed Item")
            li = QListWidgetItem(
                icons.icon("file-text", "#484f58"), f"  {label}"
            )
            self.list_widget.addItem(li)
        self.list_widget.blockSignals(False)

        # Restore previous selection, or select first item by default
        target_row = current_row if 0 <= current_row < self.list_widget.count() else 0
        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(target_row)

    # ── Form builder ──────────────────────────────────────────────────────────

    def _create_form_for_item(self, item_data):
        form_widget = QWidget()
        fl = QFormLayout(form_widget)
        fl.setSpacing(12)
        fl.setLabelAlignment(Qt.AlignRight)
        fl.setContentsMargins(0, 0, 0, 0)
        field_widgets = {}

        for field in self.schema.fields:
            val = item_data.get(field.name) if item_data else None
            label_text = field.label or field.name.replace("_", " ").capitalize()
            if field.required:
                label_text += " *"

            lbl = QLabel(label_text)
            lbl.setStyleSheet("color:#8b949e; background:transparent;")

            if field.type == "string":
                widget = QLineEdit()
                if val:
                    widget.setText(str(val))
            elif field.type == "text":
                widget = QTextEdit()
                widget.setMaximumHeight((field.rows or 5) * 24 + 12)
                if val:
                    widget.setPlainText(str(val))
            elif field.type == "number":
                widget = QDoubleSpinBox()
                widget.setRange(
                    field.min if field.min is not None else -9_999_999,
                    field.max if field.max is not None else  9_999_999
                )
                if val is not None:
                    widget.setValue(float(val))
            elif field.type == "boolean":
                widget = QCheckBox()
                if val:
                    widget.setChecked(bool(val))
            elif field.type == "image":
                widget = ImagePickerWidget()
                if val:
                    widget.set_value(str(val))
            elif field.type == "image_array":
                widget = MultipleImagePickerWidget(content_manager=self.content_manager)
                if val:
                    widget.set_values(val)
            else:
                widget = QLineEdit()
                if val:
                    widget.setText(str(val))

            field_widgets[field.name] = (field, widget)
            fl.addRow(lbl, widget)

        return form_widget, field_widgets

    def _current_item_id(self):
        """Return the id-field value of the currently selected array item, or None."""
        if self.schema.type != "array" or self.current_item_index < 0:
            return None
        item = self.data[self.current_item_index] if self.current_item_index < len(self.data) else {}
        return item.get(self.schema.id_field) or None

    def _unique_filename(self, folder: str, filename: str) -> str:
        """
        Returns a filename guaranteed to be unique within `folder` on GitHub.
        If `filename` already exists there, appends a short suffix:
          cover.png  →  cover_20250725_214512_a3f9.png
        If the file does not exist, returns the original filename unchanged.
        """
        import os, time, hashlib
        # Check if this exact path already exists in GitHub
        existing = self.content_manager.github.get_file_sha(f"{folder}/{filename}")
        if existing is None:
            return filename  # No conflict – keep original name

        # Conflict detected – generate a unique suffix
        stem, ext = os.path.splitext(filename)
        ts = time.strftime("%Y%m%d_%H%M%S")
        short_hash = hashlib.md5(f"{filename}{ts}".encode()).hexdigest()[:4]
        return f"{stem}_{ts}_{short_hash}{ext}"

    def _resolve_upload_path(self, field) -> str:
        """
        Resolve the target folder path for an image/image_array field
        based on its path_strategy and optional subfolder:

          per_item (default) : {uploads_path}/{item-id}/[subfolder]/
          flat               : {upload_path or collection_uploads_path or schema_uploads_path}/[subfolder]/
          custom             : {upload_path}/[subfolder]/
        """
        strategy = getattr(field, 'path_strategy', 'per_item')
        # Use collection-level uploads_path if defined, else fall back to global schema uploads_path
        collection_uploads = getattr(self.schema, 'uploads_path', None)
        global_uploads = self.content_manager.schema.uploads_path.rstrip("/")
        base = collection_uploads.rstrip("/") if collection_uploads else global_uploads
        field_upload_path = getattr(field, 'upload_path', None)
        subfolder = getattr(field, 'subfolder', None)

        if strategy == "custom":
            if field_upload_path:
                path = field_upload_path.rstrip("/")
            else:
                # Fallback to per_item if no upload_path provided
                strategy = "per_item"

        if strategy == "flat":
            # Use field-level upload_path if specified, otherwise use collection/global base
            path = field_upload_path.rstrip("/") if field_upload_path else base

        elif strategy == "per_item":
            item_id = self._current_item_id()
            path = f"{base}/{item_id}" if item_id else base

        # Append subfolder if defined (e.g. "screenshots" → {path}/screenshots/)
        if subfolder:
            path = f"{path}/{subfolder.strip('/')}"

        return path



    def extract_data_from_form(self):
        new_data = {}
        for name, (field, widget) in self.field_widgets.items():
            if field.type == "string":
                new_data[name] = widget.text()
            elif field.type == "text":
                new_data[name] = widget.toPlainText()
            elif field.type == "number":
                new_data[name] = widget.value()
            elif field.type == "boolean":
                new_data[name] = widget.isChecked()
            elif field.type == "image":
                val = widget.get_value()
                if widget.local_image_path:
                    import os
                    raw_filename = os.path.basename(widget.local_image_path)
                    schema_path = self._resolve_upload_path(field)
                    filename = self._unique_filename(schema_path, raw_filename)
                    target_path = f"{schema_path}/{filename}"
                    self.content_manager.add_image(target_path, widget.local_image_path)
                    json_val = schema_path
                    if json_val.startswith("public"):
                        json_val = json_val[len("public"):]
                    if not json_val.startswith("/"):
                        json_val = "/" + json_val
                    new_data[name] = f"{json_val}/{filename}".replace("//", "/")
                else:
                    new_data[name] = val
            elif field.type == "image_array":
                vals = widget.get_values()
                new_array = []
                for v in vals:
                    if v['local']:
                        import os
                        raw_filename = os.path.basename(v['local'])
                        schema_path = self._resolve_upload_path(field)
                        filename = self._unique_filename(schema_path, raw_filename)
                        target_path = f"{schema_path}/{filename}"
                        self.content_manager.add_image(target_path, v['local'])
                        json_val = schema_path
                        if json_val.startswith("public"):
                            json_val = json_val[len("public"):]
                        if not json_val.startswith("/"):
                            json_val = "/" + json_val
                        new_array.append(f"{json_val}/{filename}".replace("//", "/"))
                    else:
                        new_array.append(v['path'])
                new_data[name] = new_array
            else:
                new_data[name] = widget.text()
        return new_data

    # ── Save handlers ─────────────────────────────────────────────────────────

    def save_object(self):
        new_data = self.extract_data_from_form()
        updated_data = {**self.data, **new_data}
        self.content_manager.update_collection_content(self.schema.file, updated_data)
        QMessageBox.information(self, "Staged", "Changes staged. Use Commit & Push to publish.")

    def on_item_selected(self, index):
        if index < 0 or index >= len(self.data):
            self.save_btn.setEnabled(False)
            self.save_btn.setVisible(False)
            self.right_save_bar.setVisible(False)
            return

        self.current_item_index = index
        item_data = self.data[index]

        if self.current_form_widget:
            self.right_layout.removeWidget(self.current_form_widget)
            self.current_form_widget.deleteLater()
            self.current_form_widget = None

        self.empty_lbl.setVisible(False)

        label = (item_data.get("title") or item_data.get("name")
                 or item_data.get(self.schema.id_field) or f"Item {index + 1}")

        if self._item_title_lbl is None:
            self._item_title_lbl = QLabel()
            self._item_title_lbl.setStyleSheet(
                "font-size:13px; font-weight:600; color:#f0f6fc; background:transparent;"
            )
            self.right_layout.insertWidget(0, self._item_title_lbl)
            div = QFrame()
            div.setFrameShape(QFrame.HLine)
            div.setStyleSheet("color:#21262d;")
            self.right_layout.insertWidget(1, div)

        self._item_title_lbl.setText(label)
        self.current_form_widget, self.field_widgets = self._create_form_for_item(item_data)
        self.right_layout.insertWidget(2, self.current_form_widget)
        self.save_btn.setEnabled(True)
        self.save_btn.setVisible(True)
        self.right_save_bar.setVisible(True)
        # Scroll back to top when switching items
        self.right_scroll.verticalScrollBar().setValue(0)

    def save_array_item(self):
        if self.current_item_index < 0:
            return
        new_data = self.extract_data_from_form()
        self.data[self.current_item_index] = {**self.data[self.current_item_index], **new_data}
        self.content_manager.update_collection_content(self.schema.file, self.data)
        self.refresh_list()
        self.list_widget.setCurrentRow(self.current_item_index)
        QMessageBox.information(self, "Staged", "Item staged. Use Commit & Push to publish.")

    def add_item(self):
        new_item = {}
        if self.schema.id_field:
            new_item[self.schema.id_field] = str(uuid.uuid4())
        self.data.append(new_item)
        self.content_manager.update_collection_content(self.schema.file, self.data)
        self.refresh_list()
        self.list_widget.setCurrentRow(len(self.data) - 1)

    def delete_item(self):
        idx = self.list_widget.currentRow()
        if idx >= 0:
            item = self.data[idx]
            item_id = item.get(self.schema.id_field) if self.schema.id_field else None

            del self.data[idx]
            self.content_manager.update_collection_content(self.schema.file, self.data)

            if self.current_form_widget:
                self.right_layout.removeWidget(self.current_form_widget)
                self.current_form_widget.deleteLater()
                self.current_form_widget = None
                self.current_item_index = -1
                self.save_btn.setEnabled(False)
                self.save_btn.setVisible(False)
                self.right_save_bar.setVisible(False)
                self.empty_lbl.setVisible(True)
            self.refresh_list()

    # ── AI Actions ────────────────────────────────────────────────────────────

    def apply_ai_action(self, action):
        from core.ai_engine import (
            ACTION_ADD_ITEM, ACTION_UPDATE_ITEM, ACTION_DELETE_ITEM,
            ACTION_UPDATE_OBJ, ACTION_BATCH_UPDATE, ACTION_BATCH_DELETE
        )
        import uuid

        def find_item_idx(selector):
            if not selector:
                return -1
            sid = selector.get("id")
            title = selector.get("title")
            for i, itm in enumerate(self.data):
                if sid and str(itm.get(self.schema.id_field)) == str(sid):
                    return i
                if title and (itm.get("title") == title or itm.get("name") == title):
                    return i
            return -1

        needs_refresh = False

        if action.action == ACTION_ADD_ITEM:
            new_item = action.item_data.copy()
            if self.schema.id_field and not new_item.get(self.schema.id_field):
                new_item[self.schema.id_field] = str(uuid.uuid4())
            self.data.append(new_item)
            needs_refresh = True

        elif action.action == ACTION_UPDATE_ITEM:
            idx = find_item_idx(action.item_selector)
            if idx >= 0:
                self.data[idx].update(action.item_data)
                needs_refresh = True

        elif action.action == ACTION_DELETE_ITEM:
            idx = find_item_idx(action.item_selector)
            if idx >= 0:
                del self.data[idx]
                needs_refresh = True

        elif action.action == ACTION_UPDATE_OBJ:
            self.data.update(action.item_data)
            needs_refresh = True

        elif action.action == ACTION_BATCH_UPDATE:
            for op in action.batch_ops:
                idx = find_item_idx(op.get("item_selector"))
                if idx >= 0:
                    self.data[idx].update(op.get("item_data", {}))
                    needs_refresh = True

        elif action.action == ACTION_BATCH_DELETE:
            # Delete in reverse so indices stay valid
            for op in reversed(action.batch_ops):
                idx = find_item_idx(op.get("item_selector"))
                if idx >= 0:
                    del self.data[idx]
                    needs_refresh = True

        if needs_refresh:
            self.content_manager.update_collection_content(self.schema.file, self.data)
            if self.schema.type == "array":
                self.refresh_list()
                if self.current_item_index >= len(self.data):
                    self.current_item_index = -1
                if self.current_item_index >= 0:
                    self.on_item_selected(self.current_item_index)
                else:
                    if self.current_form_widget:
                        self.right_layout.removeWidget(self.current_form_widget)
                        self.current_form_widget.deleteLater()
                        self.current_form_widget = None
                        self.save_btn.setEnabled(False)
                        self.save_btn.setVisible(False)
                        self.right_save_bar.setVisible(False)
                        self.empty_lbl.setVisible(True)
            else:
                # For object type, just recreate the form
                if self.form_widget:
                    self.layout.itemAt(0).widget().widget().layout().removeWidget(self.form_widget)
                    self.form_widget.deleteLater()
                self.form_widget, self.field_widgets = self._create_form_for_item(self.data)
                self.layout.itemAt(0).widget().widget().layout().insertWidget(2, self.form_widget)
