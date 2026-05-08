import getpass
import psutil
import time


def get_top_processes(n: int = 5, sample_interval: float = 0.5):
    try:
        cpu_count = psutil.cpu_count(logical=True) or 1
        current_user = getpass.getuser().lower()
        processes = list(psutil.process_iter(["pid", "name", "memory_percent"]))
        # Prime CPU sampling
        for p in processes:
            try:
                p.cpu_percent(None)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        if sample_interval and sample_interval > 0:
            time.sleep(sample_interval)
        procs = []
        for p in processes:
            try:
                info = p.info
                proc_user = None
                try:
                    proc_user = (p.username() or "").lower()
                except Exception:
                    proc_user = ""
                name = (info.get("name") or "unknown").strip()
                pid = info.get("pid")
                # Filter out OS/system processes to focus on user apps
                if pid in (0, 4):
                    continue
                if name.lower() in {"system", "system idle process"}:
                    continue
                # Filter to processes owned by current user (handles DOMAIN\\user)
                if proc_user and current_user not in proc_user:
                    continue
                cpu_pct = float(p.cpu_percent(None) or 0.0) / cpu_count
                procs.append({
                    "pid": pid,
                    "name": name or "unknown",
                    "cpu_percent": cpu_pct,
                    "memory_percent": float(info.get("memory_percent") or 0.0),
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        procs.sort(key=lambda x: (x["cpu_percent"], x["memory_percent"]), reverse=True)
        return procs[:n]
    except Exception:
        return []
