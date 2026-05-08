import psutil


def get_memory_stats():
    try:
        mem = psutil.virtual_memory()
        return {
            "total": mem.total,
            "available": mem.available,
            "used": mem.used,
            "percent": mem.percent,
        }
    except Exception:
        return {"total": 0, "available": 0, "used": 0, "percent": 0.0}
