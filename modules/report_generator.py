from pathlib import Path
import pandas as pd


def generate_summary_report():
    root = Path(__file__).resolve().parent.parent
    log_path = root / "data" / "logs.csv"
    report_path = root / "data" / "reports"
    report_path.mkdir(parents=True, exist_ok=True)
    report_file = report_path / "system_report.txt"
    try:
        if not log_path.exists():
            report_file.write_text("No log data available to generate report.\n")
            return
        df = pd.read_csv(log_path)
        if df.empty:
            report_file.write_text("No log entries found.\n")
            return
        average_cpu = df["cpu_usage"].mean()
        peak_cpu = df["cpu_usage"].max()
        average_memory = df["memory_usage"].mean()
        peak_memory = df["memory_usage"].max()
        average_disk = df["disk_usage"].mean()
        peak_disk = df["disk_usage"].max()
        text = (
            "System Summary Report\n"
            "=======================\n"
            f"Average CPU Usage: {average_cpu:.2f}%\n"
            f"Peak CPU Usage: {peak_cpu:.2f}%\n"
            f"Average Memory Usage: {average_memory:.2f}%\n"
            f"Peak Memory Usage: {peak_memory:.2f}%\n"
            f"Average Disk Usage: {average_disk:.2f}%\n"
            f"Peak Disk Usage: {peak_disk:.2f}%\n"
        )
        report_file.write_text(text)
    except Exception:
        try:
            report_file.write_text("Unable to generate summary report due to an error.\n")
        except Exception:
            pass
