"""CLI: python -m tools.backup_attendance [DDMMYYYY]"""
import os
import sys
from datetime import datetime

from dotenv import load_dotenv
from mitalon import create_app
from mitalon.services.backup_sync import backup


def main():
    if len(sys.argv) > 2:
        raise SystemExit("Usage: python -m tools.backup_attendance [DDMMYYYY]")
    date_filter = sys.argv[1] if len(sys.argv) == 2 else None
    if date_filter:
        try:
            datetime.strptime(date_filter, "%d%m%Y")
        except ValueError as exc:
            raise SystemExit("Invalid date format. Expected DDMMYYYY.") from exc
    load_dotenv()
    application = create_app()
    settings = application.config
    backup(
        data_file=settings["SUBMISSIONS_FILE"],
        upload_dir=settings["UPLOAD_DIR"],
        gas_url=os.getenv("GAS_URL", ""),
        date_key=date_filter,
    )


if __name__ == "__main__":
    main()
