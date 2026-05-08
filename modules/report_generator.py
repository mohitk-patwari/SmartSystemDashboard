from pathlib import Path
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from .logger import read_logs
from . import graphs


def _ensure_reports_dir():
    root = Path(__file__).resolve().parent.parent
    report_path = root / "data" / "reports"
    report_path.mkdir(parents=True, exist_ok=True)
    return report_path


def generate_pdf_report(output_filename: str = None):
    """Generate a PDF report containing summary and graphs.

    Returns the Path to the generated PDF or None.
    """
    report_path = _ensure_reports_dir()
    if output_filename is None:
        output_filename = f"system_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    out_file = report_path / output_filename

    df = read_logs()
    try:
        with PdfPages(out_file) as pdf:
            fig_text = plt.figure(figsize=(8.5, 11))
            fig_text.clf()
            text = "System Summary Report\n\n"
            if df is None or df.empty:
                text += "No log data available."
            else:
                df = df.sort_values("timestamp")
                average_cpu = df["cpu_usage"].mean()
                peak_cpu = df["cpu_usage"].max()
                average_memory = df["memory_usage"].mean()
                peak_memory = df["memory_usage"].max()
                average_disk = df["disk_usage"].mean()
                peak_disk = df["disk_usage"].max()
                text += (
                    f"Average CPU Usage: {average_cpu:.2f}%\n"
                    f"Peak CPU Usage: {peak_cpu:.2f}%\n"
                    f"Average Memory Usage: {average_memory:.2f}%\n"
                    f"Peak Memory Usage: {peak_memory:.2f}%\n"
                    f"Average Disk Usage: {average_disk:.2f}%\n"
                    f"Peak Disk Usage: {peak_disk:.2f}%\n"
                )
            fig_text.text(0.01, 0.99, text, va="top", wrap=True)
            pdf.savefig(fig_text)
            plt.close(fig_text)

            if df is not None and not df.empty:
                try:
                    fig = graphs.fig_cpu_from_df(df)
                    pdf.savefig(fig)
                    plt.close(fig)
                except Exception:
                    pass
                try:
                    fig = graphs.fig_memory_from_df(df)
                    pdf.savefig(fig)
                    plt.close(fig)
                except Exception:
                    pass
                try:
                    fig = graphs.fig_disk_from_df(df)
                    pdf.savefig(fig)
                    plt.close(fig)
                except Exception:
                    pass

        return out_file
    except Exception:
        return None
