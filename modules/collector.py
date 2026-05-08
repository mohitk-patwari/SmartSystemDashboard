import threading
import time
from typing import Optional
from .logger import initialize_log_file, save_log
from .cpu_monitor import get_cpu_usage
from .memory_monitor import get_memory_stats
from .disk_monitor import get_disk_stats
from .network_monitor import get_network_counters
from .alerts import handle_alerts


class BackgroundCollector:
    def __init__(self, interval: int = 10, thresholds: dict = None, notify: bool = False, sound: bool = False):
        self.interval = max(1, int(interval))
        self._stop_event = threading.Event()
        self.thread: Optional[threading.Thread] = None
        self.thresholds = thresholds or {"cpu": 85, "memory": 80, "disk": 90}
        self.enable_notify = notify
        self.enable_sound = sound
        self.alert_cooldown = 60  # seconds between notifications
        self._alert_state = {}

    def start(self):
        if self.thread and self.thread.is_alive():
            return
        initialize_log_file()
        self._stop_event.clear()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        self._stop_event.set()
        if self.thread:
            self.thread.join(timeout=1)

    def _run(self):
        while not self._stop_event.is_set():
            stats = self.collect_once()
            save_log(stats)
            # handle alerts with rate limiting
            alerts = []
            try:
                alerts = handle_alerts(
                    stats,
                    thresholds=self.thresholds,
                    enable_sound=self.enable_sound,
                    enable_notify=self.enable_notify,
                    rate_limit_seconds=self.alert_cooldown,
                    _state=self._alert_state,
                )
            except Exception:
                pass
            # sleep in small increments to respond to stop
            for _ in range(int(self.interval)):
                if self._stop_event.is_set():
                    break
                time.sleep(1)

    def collect_once(self):
        cpu = get_cpu_usage()
        mem = get_memory_stats()
        disk = get_disk_stats()
        net = get_network_counters()
        stats = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "cpu_usage": cpu,
            "memory_usage": mem.get("percent", 0),
            "disk_usage": disk.get("percent", 0),
            "bytes_sent": net.get("bytes_sent", 0),
            "bytes_received": net.get("bytes_recv", net.get("bytes_received", 0)),
        }
        return stats


_singleton_collector: Optional[BackgroundCollector] = None


def get_collector():
    global _singleton_collector
    return _singleton_collector


def start_collector(interval=10, thresholds=None, notify=False, sound=False):
    global _singleton_collector
    if _singleton_collector is None:
        _singleton_collector = BackgroundCollector(interval=interval, thresholds=thresholds, notify=notify, sound=sound)
        _singleton_collector.start()
    return _singleton_collector


def stop_collector():
    global _singleton_collector
    if _singleton_collector:
        _singleton_collector.stop()
        _singleton_collector = None
