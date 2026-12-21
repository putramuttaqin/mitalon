"""Validate and persist uploaded image data."""
import base64
import binascii
from pathlib import Path
from werkzeug.utils import secure_filename


class ImageValidationError(ValueError):
    """Raised when an uploaded image cannot be decoded or stored."""


def save_base64_image(image_data, upload_dir, filename):
    if not image_data:
        raise ImageValidationError("No image provided")
    if "," in image_data and image_data.lstrip().startswith("data:"):
        image_data = image_data.split(",", 1)[1]
    try:
        image_bytes = base64.b64decode(image_data, validate=True)
    except (binascii.Error, ValueError, TypeError) as exc:
        raise ImageValidationError("Invalid image data") from exc
    if not image_bytes:
        raise ImageValidationError("Image is empty")
    safe_name = secure_filename(filename)
    if not safe_name:
        raise ImageValidationError("Invalid image filename")
    destination = Path(upload_dir) / safe_name
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(image_bytes)
    return safe_name
