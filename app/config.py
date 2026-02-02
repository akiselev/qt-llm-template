"""Application configuration."""

from pydantic import BaseModel


class WindowState(BaseModel):
    """Window state configuration."""

    width: int = 1200
    height: int = 800
    x: int = 100
    y: int = 100
    maximized: bool = False


class AppConfig(BaseModel):
    """Application configuration."""

    app_name: str = "Qt LLM Template"
    version: str = "0.1.0"
    theme: str = "dark"


class SidebarState(BaseModel):
    """Sidebar state configuration."""

    active_panel: str = "files"
    width: int = 300
    collapsed: bool = False
    min_width: int = 170
    max_width: int = 800


class BottomPanelState(BaseModel):
    """Bottom panel state configuration."""

    active_tab: str = "terminal"
    height: int = 200
    visible: bool = True
    min_height: int = 100
    max_height: int = 800


class StatusBarState(BaseModel):
    """Status bar state configuration."""

    visible: bool = True
    background_color: str = ""
