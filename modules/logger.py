import os
from pathlib import Path
import pandas as pd


def get_log_path():
    root = Path(__file__).resolve().parent.parent
    return root / "data" / "logs.csv"


def initialize_log_file():
    log_path = get_log_path()
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        if not log_path.exists():
            df = pd.DataFrame(
                columns=[
                    "timestamp",
                    "cpu_usage",
                    "memory_usage",
                    "disk_usage",
                    "bytes_sent",
                    "bytes_received",
                ]
            )
            df.to_csv(log_path, index=False)
    except Exception:
        return False
    return True


def save_log(stats):
    log_path = get_log_path()
    try:
        if not log_path.exists():
            initialize_log_file()
        row = pd.DataFrame([stats])
        row.to_csv(log_path, mode="a", header=not log_path.exists(), index=False)
    except Exception:
        try:
            initialize_log_file()
            row = pd.DataFrame([stats])
            row.to_csv(log_path, mode="a", header=False, index=False)
        except Exception:
            pass
