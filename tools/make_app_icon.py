"""Create the macOS app icon (JARVIS.app/Contents/Resources/JARVIS.icns and
assets/logo/jarvis_app_icon.png) from the menu bar robot head: white on Soulection grey.

Run from the project folder:  python tools/make_app_icon.py   (needs PySide6 and Pillow)
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

SIZE = 1024


def render(path: Path) -> None:
    from ui.tray import draw_head
    pm = QPixmap(SIZE, SIZE)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    # macOS icon grid: 824 px rounded square centred in 1024
    tile = QRectF(100, 100, 824, 824)
    grad = QLinearGradient(tile.topLeft(), tile.bottomLeft())
    grad.setColorAt(0.0, QColor("#2a2a2a"))
    grad.setColorAt(1.0, QColor("#1a1a1a"))
    p.setPen(Qt.NoPen)
    p.setBrush(grad)
    p.drawRoundedRect(tile, 185, 185)
    # head glyph, 44-unit grid scaled to ~560 px and centred
    scale = 560 / 44
    p.translate(SIZE / 2 - 22 * scale, SIZE / 2 - 21 * scale)
    p.scale(scale, scale)
    draw_head(p, QColor("#ffffff"))
    p.end()
    pm.save(str(path), "PNG")


def main() -> int:
    app = QApplication.instance() or QApplication([])  # noqa: F841 - needed for QPixmap
    png = ROOT / "assets" / "logo" / "jarvis_app_icon.png"
    render(png)
    from PIL import Image
    icns = ROOT / "JARVIS.app" / "Contents" / "Resources" / "JARVIS.icns"
    icns.parent.mkdir(parents=True, exist_ok=True)
    Image.open(png).save(icns, format="ICNS")
    print(f"Wrote {png} and {icns}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
