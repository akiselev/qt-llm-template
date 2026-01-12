"""VSCode Dark theme."""

from app.theme.base import Theme, ThemeColors

dark_theme = Theme(
    name="dark",
    colors=ThemeColors(
        background="#1e1e1e",
        background_secondary="#252526",
        background_tertiary="#2d2d30",
        foreground="#cccccc",
        foreground_secondary="#858585",
        foreground_muted="#6e6e6e",
        accent="#007acc",
        accent_hover="#1c97ea",
        accent_pressed="#0062a3",
        border="#3e3e42",
        border_light="#474747",
        success="#4ec9b0",
        warning="#dcdcaa",
        error="#f14c4c",
        info="#3794ff",
        selection="#094771",
        selection_inactive="#3a3d41",
    ),
)
