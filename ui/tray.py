"""Menu bar (macOS) / system tray icon: start or stop listening, show the window, quit.

The idle icon is the JARVIS arc-reactor emblem (assets/logo/jarvis_menubar.png, in colour).
While JARVIS is listening it turns into a mic, drawn as a mask so macOS tints it like the
other menu bar icons. If the emblem file is missing, a drawn robot head is used instead.
"""
from __future__ import annotations

from PySide6.QtCore import QObject, QPointF, QRectF, Qt
from PySide6.QtGui import QAction, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from core.assistant_state import AssistantState as S
from utils.logger import get_logger
from utils.paths import asset_path

log = get_logger("tray")
_SIZE = 44  # drawn at 2x for Retina; macOS scales it to the menu bar height


def _canvas(size: int = _SIZE) -> tuple[QPixmap, QPainter]:
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(size / _SIZE, size / _SIZE)          # shapes below are laid out on a 44 x 44 grid
    return pm, p


def draw_head(p: QPainter, colour=Qt.black) -> None:
    """Robot head on the 44 x 44 grid: antenna, rounded head, eye and mouth cut-outs.
    Also used for the app icon (tools/make_app_icon.py)."""
    p.setPen(QPen(colour, 3, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(22, 4), QPointF(22, 10))
    p.setPen(Qt.NoPen)
    p.setBrush(colour)
    p.drawEllipse(QPointF(22, 4), 3, 3)
    head = QPainterPath()
    head.addRoundedRect(QRectF(6, 11, 32, 26), 9, 9)
    eyes = QPainterPath()
    eyes.addRoundedRect(QRectF(12, 19, 7, 7), 2.5, 2.5)
    eyes.addRoundedRect(QRectF(25, 19, 7, 7), 2.5, 2.5)
    mouth = QPainterPath()
    mouth.addRoundedRect(QRectF(16, 29, 12, 3), 1.5, 1.5)
    p.drawPath(head.subtracted(eyes).subtracted(mouth))


def _head_icon() -> QIcon:
    pm, p = _canvas()
    draw_head(p)
    p.end()
    icon = QIcon(pm)
    icon.setIsMask(True)
    return icon


def _mic_icon() -> QIcon:
    pm, p = _canvas()
    p.setPen(Qt.NoPen)
    p.setBrush(Qt.black)
    p.drawRoundedRect(QRectF(15, 4, 14, 22), 7, 7)
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(Qt.black, 3, Qt.SolidLine, Qt.RoundCap))
    arc = QPainterPath()
    arc.moveTo(9, 18)
    arc.cubicTo(9, 36, 35, 36, 35, 18)
    p.drawPath(arc)
    p.drawLine(QPointF(22, 32), QPointF(22, 39))
    p.drawLine(QPointF(15, 40), QPointF(29, 40))
    p.end()
    icon = QIcon(pm)
    icon.setIsMask(True)
    return icon


class TrayIcon(QObject):
    def __init__(self, ctx, window) -> None:
        super().__init__(window)
        self.ctx, self.window = ctx, window
        emblem = asset_path("logo/jarvis_menubar.png")
        self._head = QIcon(str(emblem)) if emblem.is_file() else _head_icon()
        self._mic = _mic_icon()
        self.tray = QSystemTrayIcon(self._head, self)
        self.tray.setToolTip("J.A.R.V.I.S")

        menu = QMenu()
        self._listen = QAction("Listen", menu)
        self._listen.triggered.connect(ctx.controller.toggle_listening)
        show = QAction("Show JARVIS", menu)
        show.triggered.connect(window.show_from_tray)
        quit_ = QAction("Quit JARVIS", menu)
        quit_.triggered.connect(window.quit_app)
        menu.addAction(self._listen)
        menu.addAction(show)
        menu.addSeparator()
        menu.addAction(quit_)
        self._menu = menu                       # keep a reference; the tray does not own it
        self.tray.setContextMenu(menu)

        ctx.controller.state.changed.connect(self._on_state)

    @staticmethod
    def available() -> bool:
        return QSystemTrayIcon.isSystemTrayAvailable()

    def show(self) -> None:
        self.tray.show()
        log.info("Menu bar icon shown")

    def hide(self) -> None:
        self.tray.hide()

    def _on_state(self, _old, new, _detail: str = "") -> None:
        listening = new == S.LISTENING
        self.tray.setIcon(self._mic if listening else self._head)
        self._listen.setText("Stop listening" if listening else "Listen")
