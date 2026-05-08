from pathlib import Path
import sys

# Ensure project root is on sys.path so `modules` package is importable when Streamlit changes cwd
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from modules.cpu_monitor import get_cpu_usage, get_per_core_usage
from modules.memory_monitor import get_memory_stats
from modules.disk_monitor import get_disk_stats
from modules.network_monitor import get_network_counters
from modules.process_monitor import get_top_processes
from modules.logger import initialize_log_file, save_log, read_logs
from modules.report_generator import generate_pdf_report
from modules.alerts import handle_alerts, check_alerts
from gui.widgets import progress_with_label
from modules.collector import start_collector, stop_collector
import pandas as pd


st.set_page_config(page_title="Smart System Health Dashboard", layout="wide")


def collect_and_log():
    cpu = get_cpu_usage()
    mem = get_memory_stats()
    disk = get_disk_stats()
    net = get_network_counters()
    stats = {
        "timestamp": pd.Timestamp.now().isoformat(sep=" ", timespec="seconds"),
        "cpu_usage": cpu,
        "memory_usage": mem.get("percent", 0),
        "disk_usage": disk.get("percent", 0),
        "bytes_sent": net.get("bytes_sent", 0),
        "bytes_received": net.get("bytes_recv", net.get("bytes_received", 0)),
    }
    save_log(stats)
    return stats


def get_current_stats():
    cpu = get_cpu_usage()
    mem = get_memory_stats()
    disk = get_disk_stats()
    net = get_network_counters()
    return {
        "timestamp": pd.Timestamp.now().isoformat(sep=" ", timespec="seconds"),
        "cpu_usage": cpu,
        "memory_usage": mem.get("percent", 0),
        "disk_usage": disk.get("percent", 0),
        "bytes_sent": net.get("bytes_sent", 0),
        "bytes_received": net.get("bytes_recv", net.get("bytes_received", 0)),
    }


def main():
    initialize_log_file()
    st.title("Smart System Health Dashboard")
    st.sidebar.header("Controls")
    interval = st.sidebar.slider("Auto-collect interval (seconds)", 5, 300, 10)
    cpu_thr = st.sidebar.number_input("CPU threshold (%)", min_value=1, max_value=100, value=85)
    mem_thr = st.sidebar.number_input("Memory threshold (%)", min_value=1, max_value=100, value=80)
    disk_thr = st.sidebar.number_input("Disk threshold (%)", min_value=1, max_value=100, value=90)
    notify_toggle = st.sidebar.checkbox("Enable desktop notifications", value=False)
    sound_toggle = st.sidebar.checkbox("Enable sound alerts (system beep only)", value=False)
    cooldown = st.sidebar.number_input("Alert cooldown (seconds)", min_value=10, max_value=3600, value=60)

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Live Metrics")
        if st.button("Collect Now"):
            stats = collect_and_log()
            # ensure we have an alert state in session to enforce cooldown between manual collects
            if "alert_state" not in st.session_state:
                st.session_state["alert_state"] = {}
            try:
                alerts = handle_alerts(
                    stats,
                    thresholds={"cpu": cpu_thr, "memory": mem_thr, "disk": disk_thr},
                    enable_sound=sound_toggle,
                    enable_notify=notify_toggle,
                    rate_limit_seconds=cooldown,
                    _state=st.session_state["alert_state"],
                )
                if alerts:
                    st.warning("; ".join(alerts))
            except Exception:
                pass
            st.success("Collected and logged current stats.")
        logs = read_logs()
        if logs is not None and not logs.empty:
            # show last 100 entries
            try:
                chart_df = logs.copy()
                if 'timestamp' in chart_df.columns:
                    chart_df['timestamp'] = pd.to_datetime(chart_df['timestamp'], errors='coerce')
                    chart_df = chart_df.set_index('timestamp')
                st.line_chart(chart_df[['cpu_usage','memory_usage','disk_usage']].tail(100))
            except Exception:
                st.line_chart(logs[['cpu_usage','memory_usage','disk_usage']].tail(100))
        else:
            st.info("No logs yet. Click 'Collect Now' to begin.")

    with col2:
        st.subheader("Summary")
        stats = get_current_stats()
        progress_with_label("CPU Usage", stats.get("cpu_usage", 0))
        progress_with_label("Memory Usage", stats.get("memory_usage", 0))
        progress_with_label("Disk Usage", stats.get("disk_usage", 0))
        st.markdown("---")
        st.subheader("Top Processes")
        procs = get_top_processes(5)
        for p in procs:
            st.write(f"{p.get('name')} (PID: {p.get('pid')}) — CPU: {p.get('cpu_percent'):.1f}%  MEM: {p.get('memory_percent'):.1f}%")

    if st.sidebar.button("Start Collector"):
        start_collector(interval=interval, thresholds={"cpu": cpu_thr, "memory": mem_thr, "disk": disk_thr}, notify=notify_toggle, sound=sound_toggle)
        st.success("Background collector started.")

    if st.sidebar.button("Stop Collector"):
        stop_collector()
        st.success("Background collector stopped.")

    if st.sidebar.button("Generate PDF Report"):
        out = generate_pdf_report()
        if out:
            st.success(f"PDF report generated: {out.name}")
            try:
                with open(out, "rb") as fh:
                    data = fh.read()
                st.sidebar.download_button("Download PDF", data=data, file_name=out.name, mime="application/pdf")
            except Exception:
                st.sidebar.write(f"Report saved to {out}")
        else:
            st.error("Failed to generate report.")

    # show latest stats if available
    logs = read_logs()
    if logs is not None and not logs.empty:
        last = logs.tail(1).iloc[0]
        st.sidebar.markdown("### Latest Sample")
        st.sidebar.write(f"Timestamp: {last.get('timestamp')}")
        st.sidebar.write(f"CPU: {last.get('cpu_usage'):.1f}%")
        st.sidebar.write(f"Memory: {last.get('memory_usage'):.1f}%")
        st.sidebar.write(f"Disk: {last.get('disk_usage'):.1f}%")
        # Show alert messages based on current sidebar thresholds (UI visibility)
        try:
            latest_stats = {
                "cpu_usage": float(last.get('cpu_usage', 0)),
                "memory_usage": float(last.get('memory_usage', 0)),
                "disk_usage": float(last.get('disk_usage', 0)),
            }
            ui_alerts = check_alerts(latest_stats, thresholds={"cpu": cpu_thr, "memory": mem_thr, "disk": disk_thr})
            if ui_alerts:
                st.sidebar.warning("; ".join(ui_alerts))
        except Exception:
            pass
    else:
        st.sidebar.info("No samples yet. Start collector or click Collect Now.")


if __name__ == '__main__':
    main()
