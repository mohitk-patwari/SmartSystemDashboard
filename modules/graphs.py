import matplotlib.pyplot as plt
from .logger import read_logs


def _get_logs():
    return read_logs()


def fig_cpu_from_df(df):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(df["timestamp"], df["cpu_usage"], label="CPU Usage", color="tab:blue")
    ax.set_title("CPU Usage Over Time")
    ax.set_xlabel("Time")
    ax.set_ylabel("CPU Usage (%)")
    ax.legend()
    ax.grid(True)
    return fig


def fig_memory_from_df(df):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(df["timestamp"], df["memory_usage"], label="Memory Usage", color="tab:green")
    ax.set_title("Memory Usage Over Time")
    ax.set_xlabel("Time")
    ax.set_ylabel("Memory Usage (%)")
    ax.legend()
    ax.grid(True)
    return fig


def fig_disk_from_df(df):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(df["timestamp"], df["disk_usage"], label="Disk Usage", color="tab:red")
    ax.set_title("Disk Usage Over Time")
    ax.set_xlabel("Time")
    ax.set_ylabel("Disk Usage (%)")
    ax.legend()
    ax.grid(True)
    return fig
