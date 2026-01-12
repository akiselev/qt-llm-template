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
