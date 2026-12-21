# Mitalon

Mitalon is a Flask web application for employee attendance and official travel photo documentation at Kantor Wilayah Kementerian Hukum Aceh.

Version 3 reorganizes the repository into a Python `src` layout, uses feature-focused route and service modules, moves web assets inside the application package, and keeps runtime data outside the source code.

## Features

### Employee attendance
- Opens the device camera directly in the browser, with front/rear camera switching.
- Allows the user to choose an employee from the employee directory or type a name.
- Captures a photo or selects one from the device gallery.
- Collects local date/time, GPS coordinates, and a reverse-geocoded address.
- Shows a live watermark and embeds the same compact, responsive watermark into the saved photo.
- Uses `Tidak ditemukan` when an address cannot be resolved.
- Allows repeated attendance submissions: the newest submission replaces the previous photo and metadata for that employee on the same day.
- The attendance list displays the latest saved photo for each employee.

### Official travel documentation
- Shares the same camera, gallery, camera-switching, watermark, preview, and retake experience.
- Saves the photo and metadata separately from attendance records.
- Retains GPS coordinates in the travel metadata, while the visible watermark shows the institution, documentation label, date/time, and address.

### Daily attendance list
- Shows the latest attendance photo for each employee for the current day.
- Supports client-side name filtering.

### Backup synchronization
- Sends attendance records that are not yet synchronized to the configured Google Apps Script endpoint.
- Retries unsuccessful requests.
- Marks a record as synchronized only after the endpoint confirms success.
- Replacing an attendance photo resets its `synced` flag to `false`, so the new photo can be synchronized.

### Excel export
- Creates an Excel workbook with `Hadir`, `Tidak Hadir`, and `Summary` worksheets.

### Health check
- `GET /healthz` returns `OK`.

## Repository structure

```text
mitalon/
├── src/
│   └── mitalon/
│       ├── __init__.py                 # Flask application factory
│       ├── core/
│       │   ├── config.py               # Environment and path configuration
│       │   └── time.py                 # Asia/Jakarta date/time helpers
│       ├── routes/
│       │   ├── pages.py                # Homepage and health check
│       │   ├── attendance.py           # Attendance pages and upload API
│       │   └── travel.py               # Travel documentation page and upload API
│       ├── services/
│       │   ├── attendance.py           # Attendance business rules
│       │   ├── travel_documentation.py # Travel-photo business rules
│       │   ├── photo_storage.py        # Image validation and file storage
│       │   ├── backup_sync.py          # Google Apps Script synchronization
│       │   └── attendance_export.py    # Excel report generation
│       ├── storage/
│       │   └── attendance_store.py     # JSON attendance persistence
│       └── web/
│           ├── templates/              # Jinja page templates
│           └── assets/
│               ├── css/                # Stylesheets
│               ├── js/                 # Browser-side camera and page scripts
│               ├── images/             # UI and institutional images
│               └── data/
│                   └── employees.json  # Employee directory
├── instance/
│   ├── data/                           # Runtime JSON records
│   ├── uploads/                        # Captured and uploaded photos
│   └── exports/                        # Generated Excel workbooks
├── tools/
│   ├── backup_attendance.py            # Attendance backup command
│   └── export_attendance.py            # Excel export command
├── tests/
├── app.py                              # Backward-compatible local launcher
├── run.py                              # Recommended local launcher
├── wsgi.py                             # WSGI hosting entry point
├── pyproject.toml                      # Package and development configuration
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── .gitignore
```

The names `templates` and `assets` are intentionally kept as descriptive web-layer folders inside `src/mitalon/web/`. They are no longer mixed with the repository root. Flask's standard template and static-file mechanisms are configured to use these locations.

## Run locally (Windows PowerShell)

Create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the project and dependencies:

```powershell
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

Create your private environment file:

```powershell
Copy-Item .env.example .env
```

Add your existing `GAS_URL` to `.env` if you use Google Apps Script backup.

Start Mitalon:

```powershell
python run.py
```

Open `http://127.0.0.1:5000`.

The old command remains supported:

```powershell
python app.py
```

## Runtime data migration from V2

Before replacing your old project, make a backup of its data. Copy the contents as follows:

| Previous V2 location | New V3 location |
|---|---|
| `data/submissions.json` | `instance/data/submissions.json` |
| `data/travel_photos.json` | `instance/data/travel_photos.json` |
| `uploads/` | `instance/uploads/` |
| `exports/` | `instance/exports/` (optional) |
| `.env` | `.env` at the new project root |

The employee directory is included in the new project at `src/mitalon/web/assets/data/employees.json`; it was moved and renamed from `static/pegawai.json`.

Do not upload `.env`, employee attendance data, or personal photos to a public GitHub repository.

## Attendance replacement behavior

The attendance JSON structure remains compatible with V2:

```json
{
  "21122026": {
    "Nama Pegawai": {
      "alamat": "Banda Aceh",
      "koordinat": "5.5, 95.3",
      "image": "photo-file.jpg",
      "timestamp": "20261221_080000",
      "synced": false
    }
  }
}
```

When the same employee submits again on the same day:
- The employee name is matched without case sensitivity and with normalized whitespace.
- The existing record is replaced with the newest address, coordinates, timestamp, and photo.
- The previous photo file is deleted after the new record is saved successfully.
- The `synced` value is reset to `false`, so the newest photo can be backed up.

## Maintenance commands

Synchronize all unsynced attendance records:

```powershell
python -m tools.backup_attendance
```

Synchronize one date (`DDMMYYYY`):

```powershell
python -m tools.backup_attendance 21122026
```

Generate today's Excel attendance report:

```powershell
python -m tools.export_attendance
```

Run tests:

```powershell
pytest
```

## Environment variables

| Variable | Purpose |
|---|---|
| `GAS_URL` | Google Apps Script backup endpoint |
| `TIMEZONE` | Application timezone; defaults to `Asia/Jakarta` |
| `SECRET_KEY` | Flask secret key |
| `MITALON_INSTANCE_DIR` | Override the root runtime-data directory |
| `DATA_DIR` | Override runtime JSON data directory |
| `UPLOAD_DIR` | Override uploaded-photo directory |
| `EXPORT_DIR` | Override generated-workbook directory |
| `MAX_CONTENT_LENGTH` | Maximum incoming request size in bytes |

## Hosting / WSGI

The root `wsgi.py` inserts the `src` directory into Python's import path and exposes the Flask application as `application`.

For a WSGI host, point the WSGI configuration to this project's `wsgi.py`, use the project's virtual environment, and install dependencies with:

```bash
pip install -e .
```

Ensure the application process can write to `instance/data`, `instance/uploads`, and `instance/exports`.

Camera and geolocation require browser permission and a secure context. `localhost` is permitted by modern browsers for local development; production hosting should use HTTPS.
