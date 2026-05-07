import os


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
