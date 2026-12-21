"""JSON storage for daily attendance records."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def load_attendance(file_path):
    path = Path(file_path)
    try:
        with path.open("r", encoding="utf-8") as source:
            value = json.load(source)
            return value if isinstance(value, dict) else {}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_attendance(records, file_path):
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                            delete=False, suffix=".tmp") as target:
        json.dump(records, target, indent=2, ensure_ascii=False)
        target.write("\n")
        temporary_path = target.name
    os.replace(temporary_path, path)
