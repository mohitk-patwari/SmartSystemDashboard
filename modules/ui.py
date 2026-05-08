import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

from .system_monitor import get_complete_system_stats
from .logger import save_log, initialize_log_file
from .alerts import handle_alerts
from . import graphs
from . import report_generator


class DashboardUI:
    def __init__(self, update_interval_ms: int = 5000):
        self.update_interval = update_interval_ms
        self.root = tk.Tk()
        self.root.title("Smart System Health Dashboard")
        self.root.geometry("1000x800")

        self.enable_notifications = tk.BooleanVar(value=True)
        self.enable_sounds = tk.BooleanVar(value=False)

        control_frame = ttk.Frame(self.root)
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=8, pady=8)

        ttk.Checkbutton(control_frame, text="Enable Notifications", variable=self.enable_notifications).pack(side=tk.LEFT, padx=4)
        ttk.Checkbutton(control_frame, text="Enable Sounds", variable=self.enable_sounds).pack(side=tk.LEFT, padx=4)
        ttk.Button(control_frame, text="Generate PDF Report", command=self.generate_pdf).pack(side=tk.RIGHT)

        # plotting area
        plots_frame = ttk.Frame(self.root)
        plots_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.fig_cpu = plt.Figure(figsize=(5, 3))
        self.ax_cpu = self.fig_cpu.add_subplot(111)
        self.canvas_cpu = FigureCanvasTkAgg(self.fig_cpu, master=plots_frame)
        self.canvas_cpu.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.fig_mem = plt.Figure(figsize=(5, 3))
        self.ax_mem = self.fig_mem.add_subplot(111)
        self.canvas_mem = FigureCanvasTkAgg(self.fig_mem, master=plots_frame)
        self.canvas_mem.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.fig_disk = plt.Figure(figsize=(5, 3))
        self.ax_disk = self.fig_disk.add_subplot(111)
        self.canvas_disk = FigureCanvasTkAgg(self.fig_disk, master=plots_frame)
        self.canvas_disk.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        status_frame = ttk.Frame(self.root)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=8, pady=8)
        self.status_label = ttk.Label(status_frame, text="Starting...")
        self.status_label.pack(side=tk.LEFT)

        initialize_log_file()

        self._stopped = False

    def start(self):
        self._schedule()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()

    def _on_close(self):
        self._stopped = True
        self.root.destroy()

    def _schedule(self):
        if self._stopped:
            return
        try:
            self._update_once()
        finally:
            self.root.after(self.update_interval, self._schedule)

    def _update_once(self):
        stats = get_complete_system_stats()
        save_log(stats)
        # handle alerts
        try:
            handle_alerts(stats, enable_sound=self.enable_sounds.get(), enable_notify=self.enable_notifications.get())
        except Exception:
            pass

        # update plots from logs
        df = graphs._get_logs()
        if df is None or df.empty:
            self.status_label.config(text="No log data yet")
            return
        # show last N points
        N = 200
        df = df.tail(N)

        try:
            self.ax_cpu.clear()
            self.ax_cpu.plot(df["timestamp"], df["cpu_usage"], color="tab:blue")
            self.ax_cpu.set_title("CPU Usage")
            self.ax_cpu.set_ylabel("%")
            self.canvas_cpu.draw()
        except Exception:
            pass

        try:
            self.ax_mem.clear()
            self.ax_mem.plot(df["timestamp"], df["memory_usage"], color="tab:green")
            self.ax_mem.set_title("Memory Usage")
            self.ax_mem.set_ylabel("%")
            self.canvas_mem.draw()
        except Exception:
            pass

        try:
            self.ax_disk.clear()
            self.ax_disk.plot(df["timestamp"], df["disk_usage"], color="tab:red")
            self.ax_disk.set_title("Disk Usage")
            self.ax_disk.set_ylabel("%")
            self.canvas_disk.draw()
        except Exception:
            pass

        self.status_label.config(text=f"Last update: {stats.get('timestamp')}")

    def generate_pdf(self):
        out = report_generator.generate_pdf_report()
        if out:
            messagebox.showinfo("Report Generated", f"PDF report created: {out}")
        else:
            messagebox.showerror("Report Failed", "Failed to create PDF report.")


def start_ui():
    ui = DashboardUI(update_interval_ms=5000)
    ui.start()
