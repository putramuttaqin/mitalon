import base64
import json
from pathlib import Path

from mitalon import create_app


def make_app(tmp_path):
    data_dir = tmp_path / "data"
    upload_dir = tmp_path / "uploads"
    return create_app({
        "TESTING": True,
        "DATA_DIR": data_dir,
        "UPLOAD_DIR": upload_dir,
        "EXPORT_DIR": tmp_path / "exports",
        "SUBMISSIONS_FILE": data_dir / "submissions.json",
    })


def image_payload(value):
    return base64.b64encode(value).decode("ascii")


def test_health_check_and_pages(tmp_path):
    client = make_app(tmp_path).test_client()
    assert client.get("/healthz").status_code == 200
    assert client.get("/").status_code == 200
    assert client.get("/absen").status_code == 200
    assert client.get("/dinasluar").status_code == 200
    assert client.get("/list_absen").status_code == 200


def test_second_attendance_replaces_previous_photo_case_insensitively(tmp_path):
    app = make_app(tmp_path)
    client = app.test_client()
    first = client.post("/upload", json={
        "nama": "Nama Pegawai",
        "alamat": "Alamat lama",
        "koordinat": "5.1, 95.1",
        "image": image_payload(b"first-photo"),
    })
    assert first.status_code == 200
    first_filename = first.json["filename"]

    second = client.post("/upload", json={
        "nama": "  nama   pegawai ",
        "alamat": "Alamat terbaru",
        "koordinat": "5.2, 95.2",
        "image": image_payload(b"second-photo"),
    })
    assert second.status_code == 200
    second_filename = second.json["filename"]
    assert second_filename != first_filename

    stored = json.loads((tmp_path / "data" / "submissions.json").read_text(encoding="utf-8"))
    today_records = next(iter(stored.values()))
    assert len(today_records) == 1
    name, details = next(iter(today_records.items()))
    assert name == "Nama Pegawai"
    assert details["alamat"] == "Alamat terbaru"
    assert details["koordinat"] == "5.2, 95.2"
    assert details["image"] == second_filename
    assert details["synced"] is False
    assert not (tmp_path / "uploads" / first_filename).exists()
    assert (tmp_path / "uploads" / second_filename).read_bytes() == b"second-photo"


def test_travel_upload_saves_metadata(tmp_path):
    client = make_app(tmp_path).test_client()
    response = client.post("/upload_dinasluar", json={
        "image": image_payload(b"travel-photo"),
        "alamat": "Banda Aceh",
        "koordinat": "5.5, 95.3",
        "timestamp": "21 Desember 2026 • 12.00.00",
    })
    assert response.status_code == 200
    assert response.json["status"] == "ok"
    metadata = json.loads((tmp_path / "data" / "travel_photos.json").read_text(encoding="utf-8"))
    assert metadata[0]["alamat"] == "Banda Aceh"
    assert metadata[0]["koordinat"] == "5.5, 95.3"


def test_employee_directory_is_served_from_assets(tmp_path):
    response = make_app(tmp_path).test_client().get("/employees")
    assert response.status_code == 200
    assert response.is_json
