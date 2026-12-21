"""Mitalon application factory."""
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, send_from_directory

from mitalon.core.config import Config


def create_app(test_config=None):
    load_dotenv()
    package_dir = Path(__file__).resolve().parent
    app = Flask(
        __name__,
        template_folder=str(package_dir / "web" / "templates"),
        static_folder=str(package_dir / "web" / "assets"),
        static_url_path="/static",
    )
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    for setting in ("DATA_DIR", "UPLOAD_DIR", "EXPORT_DIR"):
        Path(app.config[setting]).mkdir(parents=True, exist_ok=True)
    Path(app.config["SUBMISSIONS_FILE"]).parent.mkdir(parents=True, exist_ok=True)

    from mitalon.routes.pages import pages
    from mitalon.routes.attendance import attendance
    from mitalon.routes.travel import travel

    app.register_blueprint(pages)
    app.register_blueprint(attendance)
    app.register_blueprint(travel)

    # Stable URL used by existing attendance-list records and old deployments.
    app.add_url_rule(
        "/uploads/<path:filename>",
        endpoint="uploaded_file",
        view_func=lambda filename: send_from_directory(app.config["UPLOAD_DIR"], filename),
    )
    return app
