from flask import Blueprint, current_app, jsonify, render_template, request

from mitalon.services.attendance import create_attendance, get_today_attendees
from mitalon.services.photo_storage import ImageValidationError

attendance = Blueprint("attendance", __name__)


@attendance.get("/absen")
def capture_page():
    return render_template(
        "capture.html", mode="attendance", page_title="Presensi Pegawai",
        upload_url="/upload",
    )


@attendance.get("/list_absen")
def attendance_list():
    config = current_app.config
    records = get_today_attendees(
        data_file=config["SUBMISSIONS_FILE"],
        timezone_name=config["TIMEZONE"],
    )
    return render_template("attendance_list.html", attendees=records)


@attendance.post("/upload")
def upload_attendance():
    payload = request.get_json(silent=True) or {}
    employee_name = str(payload.get("nama", "")).strip()
    image_data = payload.get("image", "")
    if not employee_name or not image_data:
        return jsonify({"status": "error", "message": "Nama pegawai dan foto wajib diisi."}), 400

    config = current_app.config
    try:
        filename = create_attendance(
            employee_name, payload.get("alamat", "Tidak ditemukan"),
            payload.get("koordinat", "Tidak ditemukan"), image_data,
            data_file=config["SUBMISSIONS_FILE"], upload_dir=config["UPLOAD_DIR"],
            timezone_name=config["TIMEZONE"],
        )
    except ImageValidationError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    except Exception:
        current_app.logger.exception("Attendance upload failed")
        return jsonify({"status": "error", "message": "Upload gagal. Silakan coba kembali."}), 500
    return jsonify({"status": "ok", "filename": filename})


@attendance.get("/employees")
def employee_directory():
    return current_app.send_static_file("data/employees.json")
