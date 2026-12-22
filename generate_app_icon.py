"""Rebuild the bundled LiveTranslate icon using the project's PyQt6 environment."""

import os
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QFontInfo, QGuiApplication, QPainter, QPixmap

from livetranslate.paths import RESOURCE_DIR


def main() -> None:
    if sys.platform != "win32":
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QGuiApplication(sys.argv[:1])

    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    font = QFont("Consolas", 28, QFont.Weight.Bold)
    font.setFamilies(["Consolas", "DejaVu Sans Mono", "monospace"])

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QColor(60, 130, 240))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(4, 4, 56, 56, 12, 12)
    painter.setPen(Qt.GlobalColor.white)
    painter.setFont(font)
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "LT")
    painter.end()

    output = RESOURCE_DIR / "app_icon.png"
    if not pixmap.save(str(output), "PNG"):
        raise SystemExit(f"Could not write {output}")
    print(f"Generated {output} ({QFontInfo(font).family()})")


if __name__ == "__main__":
    main()
