"""Timezone-aware date and timestamp helpers."""
from datetime import datetime
from zoneinfo import ZoneInfo


def now_local(timezone_name: str = "Asia/Jakarta") -> datetime:
    return datetime.now(ZoneInfo(timezone_name))


def date_key(timezone_name: str = "Asia/Jakarta") -> str:
    return now_local(timezone_name).strftime("%d%m%Y")


def timestamp_key(timezone_name: str = "Asia/Jakarta") -> str:
    return now_local(timezone_name).strftime("%Y%m%d_%H%M%S")
