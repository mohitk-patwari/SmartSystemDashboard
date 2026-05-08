from .utils import notify, play_alert_sound
import time


def check_alerts(stats, thresholds: dict = None):
    """Return list of alert messages based on thresholds dict {"cpu":int, "memory":int, "disk":int}."""
    alerts = []
    thr = thresholds or {}
    cpu_thr = thr.get("cpu", 85)
    mem_thr = thr.get("memory", 80)
    disk_thr = thr.get("disk", 90)
    try:
        cpu_usage = float(stats.get("cpu_usage", 0))
        memory_usage = float(stats.get("memory_usage", 0))
        disk_usage = float(stats.get("disk_usage", 0))
        if cpu_usage >= cpu_thr:
            alerts.append(f"High CPU Usage! ({cpu_usage:.1f}% >= {cpu_thr}%)")
        if memory_usage >= mem_thr:
            alerts.append(f"High Memory Usage! ({memory_usage:.1f}% >= {mem_thr}%)")
        if disk_usage >= disk_thr:
            alerts.append(f"Disk Almost Full! ({disk_usage:.1f}% >= {disk_thr}%)")
    except Exception:
        alerts.append("Unable to evaluate alerts.")
    return alerts


def handle_alerts(stats, thresholds: dict = None, enable_sound: bool = False, enable_notify: bool = False, rate_limit_seconds: int = 60, _state: dict = None):
    """Check alerts and optionally trigger notifications/sounds with rate limiting.

    _state is an internal dict used to keep track of last notification time across calls.
    """
    alerts = check_alerts(stats, thresholds=thresholds)
    if not alerts:
        return []

    message = "; ".join(alerts)
    state = _state if isinstance(_state, dict) else {}
    last = state.get("last_alert_at", 0)
    now = time.time()
    if now - last < rate_limit_seconds:
        # rate-limited; do not notify again
        return alerts
    # update state
    state["last_alert_at"] = now
    if enable_notify:
        try:
            notify("System Alert", message)
        except Exception:
            pass
    if enable_sound:
        try:
            play_alert_sound()
        except Exception:
            pass
    return alerts
