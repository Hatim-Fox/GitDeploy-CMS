"""
Shared custom widget helpers for GitDeploy CMS.
"""
from PySide6.QtWidgets import QPushButton


class HoverIconButton(QPushButton):
    """A QPushButton that swaps its icon when the mouse enters/leaves."""

    def __init__(self, text="", normal_icon=None, hover_icon=None, parent=None):
        super().__init__(text, parent)
        self._normal_icon = normal_icon
        self._hover_icon  = hover_icon
        if normal_icon:
            self.setIcon(normal_icon)

    def enterEvent(self, event):
        if self._hover_icon:
            self.setIcon(self._hover_icon)
        super().enterEvent(event)

    def leaveEvent(self, event):
        if self._normal_icon:
            self.setIcon(self._normal_icon)
        super().leaveEvent(event)
