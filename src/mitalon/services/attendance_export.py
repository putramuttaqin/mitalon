"""Create the daily attendance workbook."""
import json
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font
from mitalon.core.time import now_local


def export_today_attendance(attendance_file, pegawai_file, output_folder="exports",
                            timezone_name="Asia/Jakarta"):
    today = now_local(timezone_name).strftime("%d%m%Y")
    with Path(attendance_file).open("r", encoding="utf-8") as file:
        attendance = json.load(file)
    with Path(pegawai_file).open("r", encoding="utf-8") as file:
        pegawai = json.load(file)

    hadir = attendance.get(today, {})
    hadir_names = sorted(hadir.keys())
    tidak_hadir = sorted(name for name in pegawai if name not in hadir)
    workbook = Workbook()

    hadir_sheet = workbook.active
    hadir_sheet.title = "Hadir"
    headers = ["No", "Nama", "Jam", "Alamat", "Koordinat", "Synced"]
    for col, header in enumerate(headers, start=1):
        cell = hadir_sheet.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
    for row, name in enumerate(hadir_names, start=2):
        details = hadir[name]
        timestamp = details.get("timestamp", "")
        time_value = ""
        if len(timestamp) >= 15:
            time_value = f"{timestamp[9:11]}:{timestamp[11:13]}:{timestamp[13:15]}"
        values = [row - 1, name, time_value, details.get("alamat", ""),
                  details.get("koordinat", ""), "Yes" if details.get("synced") else "No"]
        for col, value in enumerate(values, start=1):
            hadir_sheet.cell(row=row, column=col, value=value)

    absent_sheet = workbook.create_sheet("Tidak Hadir")
    for cell, value in (("A1", "No"), ("B1", "Nama")):
        absent_sheet[cell] = value
        absent_sheet[cell].font = Font(bold=True)
    for row, name in enumerate(tidak_hadir, start=2):
        absent_sheet.cell(row=row, column=1, value=row - 1)
        absent_sheet.cell(row=row, column=2, value=name)

    summary = workbook.create_sheet("Summary")
    for row, (label, value) in enumerate([
        ("Tanggal", today), ("Total Pegawai", len(pegawai)),
        ("Hadir", len(hadir_names)), ("Tidak Hadir", len(tidak_hadir))
    ], start=1):
        summary.cell(row=row, column=1, value=label)
        summary.cell(row=row, column=2, value=value)

    output = Path(output_folder)
    output.mkdir(parents=True, exist_ok=True)
    destination = output / f"Attendance_{today}.xlsx"
    workbook.save(destination)
    return str(destination)
