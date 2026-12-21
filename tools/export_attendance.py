"""Generate today's attendance workbook."""
from mitalon import create_app
from mitalon.services.attendance_export import export_today_attendance


def main():
    application = create_app()
    settings = application.config
    output = export_today_attendance(
        settings["SUBMISSIONS_FILE"],
        settings["EMPLOYEE_DIRECTORY_FILE"],
        settings["EXPORT_DIR"],
        settings["TIMEZONE"],
    )
    print(f"Attendance workbook created: {output}")


if __name__ == "__main__":
    main()
