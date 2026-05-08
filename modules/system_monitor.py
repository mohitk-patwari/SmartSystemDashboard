import datetime
import os
import psutil


def get_cpu_usage():
    try:
        return psutil.cpu_percent(interval=1)
    except Exception:
        return 0.0


def get_memory_usage():
    try:
        memory = psutil.virtual_memory()
        return {
            "total": memory.total,
            "used": memory.used,
            "free": memory.available,
            "percent": memory.percent,
        }
    except Exception:
        return {
            "total": 0,
            "used": 0,
            "free": 0,
            "percent": 0.0,
        }


def get_disk_usage():
    try:
        disk = psutil.disk_usage(os.path.abspath(os.sep))
        return {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": disk.percent,
        }
    except Exception:
        return {
            "total": 0,
            "used": 0,
            "free": 0,
            "percent": 0.0,
        }


def get_network_usage():
    try:
        network = psutil.net_io_counters()
        return {
            "bytes_sent": network.bytes_sent,
            "bytes_received": network.bytes_recv,
        }
    except Exception:
        return {
            "bytes_sent": 0,
            "bytes_received": 0,
        }


def get_complete_system_stats():
    try:
        cpu_usage = get_cpu_usage()
        memory = get_memory_usage()
        disk = get_disk_usage()
        network = get_network_usage()
        return {
            "timestamp": datetime.datetime.now().isoformat(sep=" ", timespec="seconds"),
            "cpu_usage": cpu_usage,
            "memory_usage": memory.get("percent", 0.0),
            "disk_usage": disk.get("percent", 0.0),
            "bytes_sent": network.get("bytes_sent", 0),
            "bytes_received": network.get("bytes_received", 0),
        }
    except Exception:
        return {
            "timestamp": datetime.datetime.now().isoformat(sep=" ", timespec="seconds"),
            "cpu_usage": 0.0,
            "memory_usage": 0.0,
            "disk_usage": 0.0,
            "bytes_sent": 0,
            "bytes_received": 0,
        }
