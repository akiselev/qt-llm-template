"""Base theme models."""

from pydantic import BaseModel


class ThemeColors(BaseModel):
    """Color palette for a theme."""

    # Background colors
    background: str = "#1e1e1e"
    background_secondary: str = "#252526"
    background_tertiary: str = "#2d2d30"

    # Foreground colors
    foreground: str = "#cccccc"
    foreground_secondary: str = "#858585"
    foreground_muted: str = "#6e6e6e"

    # Accent colors
    accent: str = "#007acc"
    accent_hover: str = "#1c97ea"
    accent_pressed: str = "#0062a3"

    # Borders
    border: str = "#3e3e42"
    border_light: str = "#474747"

    # Status colors
    success: str = "#4ec9b0"
    warning: str = "#dcdcaa"
    error: str = "#f14c4c"
    info: str = "#3794ff"

    # Selection
    selection: str = "#094771"
    selection_inactive: str = "#3a3d41"


class ThemeFonts(BaseModel):
    """Font settings for a theme."""

    family: str = "Segoe UI"
    family_mono: str = "Consolas"
    size: int = 13
    size_small: int = 11
    size_large: int = 15


class ThemeSpacing(BaseModel):
    """Spacing settings for a theme."""

    xs: int = 2
    sm: int = 4
    md: int = 8
    lg: int = 16
    xl: int = 24


class Theme(BaseModel):
    """Complete theme definition.

    Usage:
        theme = Theme(
            name="my-theme",
            colors=ThemeColors(background="#000000", accent="#ff0000")
        )
    """

    name: str
    colors: ThemeColors = ThemeColors()
    fonts: ThemeFonts = ThemeFonts()
    spacing: ThemeSpacing = ThemeSpacing()
