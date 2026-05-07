def check_alerts(stats):
    alerts = []
    try:
        cpu_usage = float(stats.get("cpu_usage", 0))
        memory_usage = float(stats.get("memory_usage", 0))
        disk_usage = float(stats.get("disk_usage", 0))
        if cpu_usage > 85:
            alerts.append("High CPU Usage!")
        if memory_usage > 80:
            alerts.append("High Memory Usage!")
        if disk_usage > 90:
            alerts.append("Disk Almost Full!")
    except Exception:
        alerts.append("Unable to evaluate alerts.")
    return alerts
