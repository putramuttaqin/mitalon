"""Environment-backed application settings."""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
PACKAGE_ROOT = Path(__file__).resolve().parents[1]
INSTANCE_DIR = Path(os.getenv("MITALON_INSTANCE_DIR", PROJECT_ROOT / "instance"))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-this-in-production")
    TIMEZONE = os.getenv("TIMEZONE", "Asia/Jakarta")
    DATA_DIR = Path(os.getenv("DATA_DIR", INSTANCE_DIR / "data"))
    UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", INSTANCE_DIR / "uploads"))
    EXPORT_DIR = Path(os.getenv("EXPORT_DIR", INSTANCE_DIR / "exports"))
    SUBMISSIONS_FILE = DATA_DIR / "submissions.json"
    TRAVEL_RECORDS_FILE = DATA_DIR / "travel_photos.json"
    EMPLOYEE_DIRECTORY_FILE = PACKAGE_ROOT / "web" / "assets" / "data" / "employees.json"
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", 12 * 1024 * 1024))
    JSON_SORT_KEYS = False
