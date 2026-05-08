import psutil


def get_cpu_usage():
    try:
        return psutil.cpu_percent(interval=0.5)
    except Exception:
        return 0.0


def get_per_core_usage():
    try:
        return psutil.cpu_percent(interval=0.5, percpu=True)
    except Exception:
        return []


def get_cpu_freq():
    try:
        freq = psutil.cpu_freq()
        if freq:
            return {"current": freq.current, "min": freq.min, "max": freq.max}
    except Exception:
        pass
    return {"current": 0.0, "min": 0.0, "max": 0.0}
