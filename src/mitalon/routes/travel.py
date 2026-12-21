from flask import Blueprint, current_app, jsonify, render_template, request

from mitalon.services.photo_storage import ImageValidationError
from mitalon.services.travel_documentation import save_travel_photo

travel = Blueprint("travel", __name__)


@travel.get("/dinasluar")
def capture_travel_photo():
    return render_template(
        "capture.html", mode="travel",
        page_title="Dokumentasi Perjalanan Dinas",
        upload_url="/upload_dinasluar",
    )


@travel.post("/upload_dinasluar")
def upload_travel_photo():
    payload = request.get_json(silent=True) or {}
    image_data = payload.get("image", "")
    if not image_data:
        return jsonify({"status": "error", "message": "Foto wajib diisi."}), 400

    config = current_app.config
    try:
        filename = save_travel_photo(
            image_data, upload_dir=config["UPLOAD_DIR"], data_dir=config["DATA_DIR"],
            address=payload.get("alamat", "Tidak ditemukan"),
            coordinates=payload.get("koordinat", "Tidak ditemukan"),
            captured_at=payload.get("timestamp", ""),
            timezone_name=config["TIMEZONE"],
        )
    except ImageValidationError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    except Exception:
        current_app.logger.exception("Travel photo upload failed")
        return jsonify({"status": "error", "message": "Upload gagal. Silakan coba kembali."}), 500
    return jsonify({"status": "ok", "filename": filename})
