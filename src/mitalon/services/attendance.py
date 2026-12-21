"""Attendance submission and daily-list business rules."""
from datetime import datetime
from pathlib import Path

from mitalon.core.time import now_local
from mitalon.services.photo_storage import save_base64_image
from mitalon.storage.attendance_store import load_attendance, save_attendance


def normalize_employee_name(name):
    return " ".join(str(name or "").strip().split()).casefold()


def create_attendance(name, address, coordinates, image_data, *, data_file, upload_dir,
                      timezone_name="Asia/Jakarta"):
    """Create or replace today's record for an employee.

    A repeated submission by the same employee replaces the previous photo and
    metadata. Name matching is case-insensitive and ignores repeated whitespace.
    """
    display_name = " ".join(str(name or "").strip().split())
    if not display_name:
        raise ValueError("Employee name is required")

    current = now_local(timezone_name)
    timestamp = current.strftime("%Y%m%d_%H%M%S")
    day_key = current.strftime("%d%m%Y")
    safe_name = normalize_employee_name(display_name).replace(" ", "_")
    filename = f"{timestamp}_{current.microsecond:06d}_{safe_name}.jpg"
    saved_filename = save_base64_image(image_data, upload_dir, filename)

    records = load_attendance(data_file)
    day_records = records.setdefault(day_key, {})
    existing_key = next(
        (key for key in day_records if normalize_employee_name(key) == normalize_employee_name(display_name)),
        display_name,
    )
    previous = day_records.get(existing_key, {})
    day_records[existing_key] = {
        "alamat": address or "Tidak ditemukan",
        "koordinat": coordinates or "Tidak ditemukan",
        "image": saved_filename,
        "timestamp": timestamp,
        "synced": False,
    }
    save_attendance(records, data_file)

    # Delete the replaced image only after the new record has been saved.
    old_image = previous.get("image")
    if old_image and old_image != saved_filename:
        old_path = Path(upload_dir) / old_image
        try:
            old_path.unlink(missing_ok=True)
        except OSError:
            pass
    return saved_filename


def get_today_attendees(*, data_file, timezone_name="Asia/Jakarta"):
    today = now_local(timezone_name).strftime("%d%m%Y")
    day_records = load_attendance(data_file).get(today, {})
    attendees = []
    for name, details in day_records.items():
        timestamp = details.get("timestamp", "")
        try:
            timestamp = datetime.strptime(timestamp, "%Y%m%d_%H%M%S").strftime("%d/%m/%Y - %H:%M:%S")
        except (TypeError, ValueError):
            pass
        attendees.append({
            "name": name,
            "alamat": details.get("alamat", ""),
            "image": details.get("image", ""),
            "timestamp": timestamp,
        })
    attendees.sort(key=lambda item: item["timestamp"], reverse=True)
    return attendees
