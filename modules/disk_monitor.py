import psutil


def get_disk_stats():
    try:
        parts = psutil.disk_partitions(all=False)
        usage_list = []
        for p in parts:
            try:
                u = psutil.disk_usage(p.mountpoint)
                usage_list.append({
                    "device": p.device,
                    "mountpoint": p.mountpoint,
                    "total": u.total,
                    "used": u.used,
                    "free": u.free,
                    "percent": u.percent,
                })
            except Exception:
                continue
        # aggregate percent as max of partitions
        percent = max((item.get("percent", 0) for item in usage_list), default=0)
        return {"partitions": usage_list, "percent": percent}
    except Exception:
        return {"partitions": [], "percent": 0.0}
