from colorama import Fore, Style, init
from modules.logger import initialize_log_file
from modules.utils import format_bytes, print_dashboard_header
import shutil
import subprocess


def format_usage(value):
    try:
        usage = float(value)
        if usage >= 90:
            return f"{Fore.RED}{usage:.1f}%{Style.RESET_ALL}"
        if usage >= 70:
            return f"{Fore.YELLOW}{usage:.1f}%{Style.RESET_ALL}"
        return f"{Fore.GREEN}{usage:.1f}%{Style.RESET_ALL}"
    except (TypeError, ValueError):
        return f"{Fore.RED}N/A{Style.RESET_ALL}"


def format_alert_message(message):
    return f"{Fore.RED}{message}{Style.RESET_ALL}"


def display_dashboard(stats, alerts, processes):
    print_dashboard_header()
    print()
    print(f"CPU Usage: {format_usage(stats.get('cpu_usage', 0))}")
    print(f"Memory Usage: {format_usage(stats.get('memory_usage', 0))}")
    print(f"Disk Usage: {format_usage(stats.get('disk_usage', 0))}")
    print()
    print("Network:")
    print(f"Bytes Sent: {format_bytes(stats.get('bytes_sent', 0))}")
    print(f"Bytes Received: {format_bytes(stats.get('bytes_received', 0))}")
    print()
    print("Top Processes:")
    print("-----------------------------------------")
    if not processes:
        print(f"{Fore.YELLOW}No process data available.{Style.RESET_ALL}")
    else:
        for process in processes:
            pid = process.get("pid")
            name = process.get("name")
            cpu = process.get("cpu_percent")
            memory = process.get("memory_percent")
            print(
                f"{name} (PID: {pid}) | CPU: {cpu:.1f}% | Memory: {memory:.1f}%"
            )
    print()
    print("ALERTS:")
    print("-----------------------------------------")
    if alerts:
        for message in alerts:
            print(format_alert_message(message))
    else:
        print(f"{Fore.GREEN}No alerts detected. System is stable.{Style.RESET_ALL}")
    print()


def run_dashboard():
    initialize_log_file()
    st_exe = shutil.which("streamlit")
    if not st_exe:
        print("Streamlit is not installed. Install requirements and run: streamlit run gui/dashboard.py")
        return
    # attempt to launch streamlit app
    try:
        subprocess.run([st_exe, "run", "gui/dashboard.py"], check=False)
    except Exception as e:
        print(f"Unable to launch Streamlit: {e}")


if __name__ == "__main__":
    init(autoreset=True)
    run_dashboard()
