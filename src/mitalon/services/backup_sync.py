"""Synchronize unsynced attendance entries with the configured Google Apps Script."""
import base64
import time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
from tqdm import tqdm
from mitalon.storage.attendance_store import load_attendance, save_attendance


def backup(*, data_file, upload_dir, gas_url, date_key=None, max_retries=3, retry_delay=2):
    if not gas_url:
        raise ValueError("GAS_URL is not configured. Set it in your .env file.")
    submissions = load_attendance(data_file)
    if date_key:
        if date_key not in submissions:
            print(f"No submissions found for {date_key}")
            return {"uploaded": 0, "failed": 0, "failures": []}
        dates = {date_key: submissions[date_key]}
    else:
        dates = submissions

    entries = [(day, name, details) for day, people in dates.items()
               for name, details in people.items() if not details.get("synced", False)]
    if not entries:
        print("All submissions are already synced.")
        return {"uploaded": 0, "failed": 0, "failures": []}

    success, failed, failures = 0, 0, []
    for day, name, details in tqdm(entries, desc="Uploading", unit="entry", dynamic_ncols=True):
        image_name = details.get("image")
        image_path = Path(upload_dir) / image_name if image_name else None
        if not image_path or not image_path.is_file():
            failed += 1
            failures.append({"name": name, "date": day, "reasons": [f"Image file missing: {image_path}"]})
            continue
        try:
            image_b64 = base64.b64encode(image_path.read_bytes()).decode("utf-8")
        except OSError as exc:
            failed += 1
            failures.append({"name": name, "date": day, "reasons": [f"Failed to read image: {exc}"]})
            continue
        payload = {"nama": name, "alamat": details.get("alamat", ""),
                   "koordinat": details.get("koordinat", ""),
                   "timestamp": details.get("timestamp", ""), "image": image_b64}
        errors, uploaded = [], False
        for attempt in range(1, max_retries + 1):
            try:
                response = requests.post(gas_url, json=payload, timeout=30)
                if response.status_code != 200:
                    errors.append(f"Attempt {attempt}: HTTP {response.status_code}: {response.text}")
                else:
                    try:
                        result = response.json()
                    except ValueError:
                        result = {"status": "error", "message": "Invalid JSON response"}
                    if result.get("status") == "success":
                        details["synced"] = True
                        save_attendance(submissions, data_file)
                        uploaded = True
                        success += 1
                        break
                    errors.append(f"Attempt {attempt}: {result.get('message', 'Unknown GAS error')}")
            except requests.RequestException as exc:
                errors.append(f"Attempt {attempt}: {exc}")
            if attempt < max_retries:
                time.sleep(retry_delay)
        if not uploaded:
            failed += 1
            failures.append({"name": name, "date": day, "reasons": errors})

    print("\n" + "=" * 60)
    print("Finished at " + datetime.now(ZoneInfo("Asia/Jakarta")).strftime("%Y-%m-%d %H:%M:%S"))
    print(f"Processed Date : {date_key or 'ALL'}")
    print(f"Uploaded       : {success}")
    print(f"Failed         : {failed}")
    for item in failures:
        print(f"\n[{item['date']}] {item['name']}")
        for reason in item["reasons"]:
            print(f"Reason : {reason}")
    return {"uploaded": success, "failed": failed, "failures": failures}
