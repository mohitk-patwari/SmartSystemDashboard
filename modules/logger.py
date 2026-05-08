from pathlib import Path
import pandas as pd
from datetime import datetime, timedelta


def get_log_path():
    root = Path(__file__).resolve().parent.parent
    return root / "data" / "logs.csv"


def initialize_log_file():
    log_path = get_log_path()
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        if not log_path.exists():
            # create empty CSV with headers
            df = pd.DataFrame(columns=["timestamp", "cpu_usage", "memory_usage", "disk_usage", "bytes_sent", "bytes_received"])
            df.to_csv(log_path, index=False)
        # perform a quick rotation/prune of old logs
        try:
            rotate_logs()
        except Exception:
            pass
    except Exception:
        return False
    return True


def save_log(stats):
    log_path = get_log_path()
    try:
        if not log_path.exists():
            initialize_log_file()
        # append as CSV row using pandas
        row = pd.DataFrame([{
            "timestamp": stats.get("timestamp"),
            "cpu_usage": stats.get("cpu_usage"),
            "memory_usage": stats.get("memory_usage"),
            "disk_usage": stats.get("disk_usage"),
            "bytes_sent": stats.get("bytes_sent"),
            "bytes_received": stats.get("bytes_received"),
        }])
        row.to_csv(log_path, mode="a", header=not log_path.exists(), index=False)
    except Exception:
        try:
            initialize_log_file()
            row = pd.DataFrame([{
                "timestamp": stats.get("timestamp"),
                "cpu_usage": stats.get("cpu_usage"),
                "memory_usage": stats.get("memory_usage"),
                "disk_usage": stats.get("disk_usage"),
                "bytes_sent": stats.get("bytes_sent"),
                "bytes_received": stats.get("bytes_received"),
            }])
            row.to_csv(log_path, mode="a", header=not log_path.exists(), index=False)
        except Exception:
            pass


def rotate_logs(keep_days: int = 7):
    """Keep only the last `keep_days` of logs in the CSV file.

    This reads the CSV, filters by timestamp, and writes back.
    """
    log_path = get_log_path()
    if not log_path.exists():
        return False
    try:
        df = pd.read_csv(log_path)
        if df.empty or "timestamp" not in df.columns:
            return True
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        cutoff = datetime.now() - timedelta(days=keep_days)
        df = df[df["timestamp"] >= cutoff]
        df.to_csv(log_path, index=False)
        return True
    except Exception:
        return False


def read_logs():
    log_path = get_log_path()
    if not log_path.exists():
        return None
    try:
        df = pd.read_csv(log_path)
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        return df
    except Exception:
        return None
