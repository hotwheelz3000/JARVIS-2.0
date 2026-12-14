"""Run-at-login registration for the current user: Windows Run key, or a macOS LaunchAgent."""
from __future__ import annotations

import sys
from pathlib import Path

from utils.logger import get_logger
from utils.paths import PROJECT_ROOT

log = get_logger("startup")
_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
_NAME = "JARVIS"


_MAC_LABEL = "com.jarvis.assistant"


def _mac_plist() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"{_MAC_LABEL}.plist"


def supported() -> bool:
    return sys.platform in ("win32", "darwin")


def label() -> str:
    return "Start JARVIS when I log in to my Mac" if sys.platform == "darwin" \
        else "Start JARVIS when I sign in to Windows"


def _mac_set(enabled: bool) -> bool:
    import plistlib
    path = _mac_plist()
    try:
        if enabled:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("wb") as fh:
                plistlib.dump({
                    "Label": _MAC_LABEL,
                    "ProgramArguments": [sys.executable, str(PROJECT_ROOT / "main.py")],
                    "WorkingDirectory": str(PROJECT_ROOT),
                    "RunAtLoad": True,
                    "ProcessType": "Interactive",
                }, fh)
        else:
            path.unlink(missing_ok=True)
        log.info("Start at login (macOS): %s", enabled)
        return True
    except OSError as exc:
        log.error("Could not update the LaunchAgent: %s", exc)
        return False


def _command() -> str:
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    exe = Path(sys.executable)
    pythonw = exe.with_name("pythonw.exe")
    runner = pythonw if pythonw.is_file() else exe
    return f'"{runner}" "{PROJECT_ROOT / "main.py"}"'


def is_enabled() -> bool:
    if sys.platform == "darwin":
        return _mac_plist().is_file()
    if not supported():
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _KEY) as key:
            winreg.QueryValueEx(key, _NAME)
            return True
    except OSError:
        return False


def set_enabled(enabled: bool) -> bool:
    if sys.platform == "darwin":
        return _mac_set(enabled)
    if not supported():
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _KEY, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                winreg.SetValueEx(key, _NAME, 0, winreg.REG_SZ, _command())
            else:
                try:
                    winreg.DeleteValue(key, _NAME)
                except FileNotFoundError:
                    pass
        log.info("Start with Windows: %s", enabled)
        return True
    except OSError as exc:
        log.error("Could not update startup entry: %s", exc)
        return False
