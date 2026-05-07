import psutil


def get_top_processes():
    processes = []
    try:
        for process in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
            try:
                info = process.info
                name = info.get("name") or "Unknown"
                cpu_percent = info.get("cpu_percent") or 0.0
                memory_percent = info.get("memory_percent") or 0.0
                processes.append(
                    {
                        "pid": info.get("pid"),
                        "name": name,
                        "cpu_percent": float(cpu_percent),
                        "memory_percent": float(memory_percent),
                    }
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        processes.sort(key=lambda item: item["memory_percent"], reverse=True)
        return processes[:5]
    except Exception:
        return []
