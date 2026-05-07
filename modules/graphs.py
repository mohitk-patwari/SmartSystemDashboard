from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def _get_logs():
    root = Path(__file__).resolve().parent.parent
    log_path = root / "data" / "logs.csv"
    if not log_path.exists():
        return None
    try:
        df = pd.read_csv(log_path)
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        return df
    except Exception:
        return None


def _save_figure(fig, filename):
    root = Path(__file__).resolve().parent.parent
    report_path = root / "data" / "reports"
    report_path.mkdir(parents=True, exist_ok=True)
    try:
        fig.savefig(report_path / filename, bbox_inches="tight")
    except Exception:
        pass
    finally:
        plt.close(fig)


def plot_cpu_graph():
    df = _get_logs()
    if df is None or df.empty:
        return
    try:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(df["timestamp"], df["cpu_usage"], label="CPU Usage", color="tab:blue", marker="o")
        ax.set_title("CPU Usage Over Time")
        ax.set_xlabel("Time")
        ax.set_ylabel("CPU Usage (%)")
        ax.legend()
        ax.grid(True)
        _save_figure(fig, "cpu_usage.png")
    except Exception:
        pass


def plot_memory_graph():
    df = _get_logs()
    if df is None or df.empty:
        return
    try:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(df["timestamp"], df["memory_usage"], label="Memory Usage", color="tab:green", marker="o")
        ax.set_title("Memory Usage Over Time")
        ax.set_xlabel("Time")
        ax.set_ylabel("Memory Usage (%)")
        ax.legend()
        ax.grid(True)
        _save_figure(fig, "memory_usage.png")
    except Exception:
        pass


def plot_disk_graph():
    df = _get_logs()
    if df is None or df.empty:
        return
    try:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(df["timestamp"], df["disk_usage"], label="Disk Usage", color="tab:red", marker="o")
        ax.set_title("Disk Usage Over Time")
        ax.set_xlabel("Time")
        ax.set_ylabel("Disk Usage (%)")
        ax.legend()
        ax.grid(True)
        _save_figure(fig, "disk_usage.png")
    except Exception:
        pass
