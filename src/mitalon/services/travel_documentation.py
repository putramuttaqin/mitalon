"""Save official travel photos and their supporting metadata."""
import json
from pathlib import Path
from datetime import datetime

from mitalon.core.time import timestamp_key
from mitalon.services.photo_storage import save_base64_image


def save_travel_photo(image_data, *, upload_dir, data_dir, address="Tidak ditemukan",
                      coordinates="Tidak ditemukan", captured_at="", timezone_name="Asia/Jakarta"):
    stamp = timestamp_key(timezone_name)
    filename = f"official_travel_{stamp}_{datetime.now().microsecond:06d}.jpg"
    saved_name = save_base64_image(image_data, upload_dir, filename)
    metadata_path = Path(data_dir) / "travel_photos.json"
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        records = json.loads(metadata_path.read_text(encoding="utf-8"))
        if not isinstance(records, list):
            records = []
    except (FileNotFoundError, json.JSONDecodeError):
        records = []
    records.append({
        "image": saved_name,
        "alamat": address or "Tidak ditemukan",
        "koordinat": coordinates or "Tidak ditemukan",
        "timestamp": captured_at or stamp,
    })
    temporary_path = metadata_path.with_suffix(".json.tmp")
    temporary_path.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary_path.replace(metadata_path)
    return saved_name
