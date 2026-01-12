"""VSCode Light theme."""

from app.theme.base import Theme, ThemeColors

light_theme = Theme(
    name="light",
    colors=ThemeColors(
        background="#ffffff",
        background_secondary="#f3f3f3",
        background_tertiary="#e8e8e8",
        foreground="#333333",
        foreground_secondary="#6e6e6e",
        foreground_muted="#9e9e9e",
        accent="#005fb8",
        accent_hover="#0078d4",
        accent_pressed="#004c93",
        border="#cccccc",
        border_light="#e0e0e0",
        success="#14a078",
        warning="#bf8803",
        error="#e51400",
        info="#0078d4",
        selection="#add6ff",
        selection_inactive="#e4e6f1",
    ),
)
