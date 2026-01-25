"""Tooltip helper for installing tooltips on widgets."""

from typing import Optional

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QWidget


class Tooltip:
    """Static helper for installing tooltips.

    Usage:
        Tooltip.install(button, "Click me", "This performs an action")
        Tooltip.install(button, "Search", delay=500)
    """

    @staticmethod
    def install(
        widget: QWidget,
        title: str,
        description: Optional[str] = None,
        delay: int = 500,
    ) -> None:
        """Install tooltip on widget.

        Args:
            widget: Widget to add tooltip to
            title: Tooltip title
            description: Optional description text
            delay: Delay in milliseconds before showing
        """
        tooltip_text = title
        if description:
            tooltip_text = f"<b>{title}</b><br/>{description}"

        widget.setToolTip(tooltip_text)
