"""Resources package for fonts, icons, and other assets."""

import logging
from PySide6.QtGui import QFontDatabase

logger = logging.getLogger(__name__)


def register_fonts() -> None:
    """Register application fonts.

    Attempts to register Font Awesome 6 Free font. Logs warning if font
    cannot be loaded, in which case Icon widget will fall back to system font.
    """
    font_id = QFontDatabase.addApplicationFont("Font Awesome 6 Free")

    if font_id == -1:
        logger.warning(
            "Font Awesome 6 Free font not available. Icons will render as "
            "fallback characters. To fix: install Font Awesome 6 Free font "
            "or bundle TTF in app/resources/fonts/"
        )
