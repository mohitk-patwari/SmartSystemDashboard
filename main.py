import time
from colorama import Fore, Style, init

from modules.alerts import check_alerts
from modules.graphs import plot_cpu_graph, plot_disk_graph, plot_memory_graph
from modules.logger import initialize_log_file, save_log
from modules.process_monitor import get_top_processes
from modules.report_generator import generate_summary_report
from modules.system_monitor import get_complete_system_stats
from modules.utils import clear_terminal, format_bytes, print_dashboard_header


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
    while True:
        try:
            clear_terminal()
            stats = get_complete_system_stats()
            save_log(stats)
            alerts = check_alerts(stats)
            processes = get_top_processes()
            generate_summary_report()
            plot_cpu_graph()
            plot_memory_graph()
            plot_disk_graph()
            display_dashboard(stats, alerts, processes)
            time.sleep(2)
        except KeyboardInterrupt:
            print(f"\n{Fore.CYAN}Dashboard stopped by user.{Style.RESET_ALL}")
            break
        except Exception as error:
            print(f"{Fore.RED}Unexpected error: {error}{Style.RESET_ALL}")
            time.sleep(2)


if __name__ == "__main__":
    init(autoreset=True)
    run_dashboard()
