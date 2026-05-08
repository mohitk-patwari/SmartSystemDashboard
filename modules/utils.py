import os
import platform
from datetime import datetime


def clear_terminal():
    try:
        if os.name == "nt":
            os.system("cls")
        else:
            os.system("clear")
    except Exception:
        pass


def format_bytes(size_in_bytes):
    try:
        size = float(size_in_bytes)
        if size < 0:
            return "0 B"
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} PB"
    except Exception:
        return "0 B"


def print_dashboard_header():
    print("=========================================")
    print(" SMART SYSTEM HEALTH DASHBOARD")
    print("=========================================")


def get_os():
    """Return a short identifier for the current OS."""
    try:
        name = platform.system().lower()
        if name.startswith("windows"):
            return "windows"
        if name.startswith("darwin"):
            return "macos"
        if name.startswith("linux"):
            return "linux"
        return name
    except Exception:
        return "unknown"


def notify(title: str, message: str):
    """Try to show a desktop notification; fall back to printing."""
    try:
        from plyer import notification

        notification.notify(title=title or "Smart Dashboard", message=message or "", app_name="Smart System Health Dashboard")
    except Exception:
        try:
            # Simple fallback: print to terminal with timestamp
            print(f"[{datetime.now().isoformat(sep=' ', timespec='seconds')}] NOTIFICATION: {title} - {message}")
        except Exception:
            pass


def play_alert_sound(duration_ms: int = 500, freq: int = 1000):
    """Play a short system beep. On Windows uses winsound; otherwise emits a bell character."""
    try:
        if os.name == "nt":
            import winsound

            winsound.Beep(freq, duration_ms)
        else:
            print('\a', end='')
    except Exception:
        try:
            print('\a', end='')
        except Exception:
            pass


# removed file-based sound playback: system beep only now


# sound file listing removed
