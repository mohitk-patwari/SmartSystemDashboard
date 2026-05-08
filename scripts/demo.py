"""Demo script: start background collector for a short period and generate a PDF report."""
import time
from modules.collector import start_collector, stop_collector
from modules.report_generator import generate_pdf_report


def run_demo(duration_seconds: int = 15):
    c = start_collector(interval=2, notify=False, sound=False)
    try:
        print("Collector started for demo...")
        time.sleep(duration_seconds)
    finally:
        stop_collector()
        print("Collector stopped. Generating PDF report...")
        out = generate_pdf_report()
        if out:
            print("PDF generated:", out)
        else:
            print("PDF generation failed.")


if __name__ == '__main__':
    run_demo()
