import psutil


def get_network_counters():
    try:
        net = psutil.net_io_counters()
        return {"bytes_sent": net.bytes_sent, "bytes_recv": net.bytes_recv}
    except Exception:
        return {"bytes_sent": 0, "bytes_recv": 0}
