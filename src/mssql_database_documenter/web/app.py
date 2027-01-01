"""Flask application factory and loopback-only server launcher."""

from __future__ import annotations

import os
from pathlib import Path
import secrets
import sys
import threading
import webbrowser

from flask import Flask, g, render_template
from werkzeug.serving import WSGIRequestHandler, make_server

from .. import __product_version__, __version__
from ..config import Settings
from ..comparison.budgets import DEFAULT_LIMITS, ComparisonLimits
from .file_browser import FileBrowser, PathSecurityError
from .job_manager import JobManager
from .operator import OperatorAuthority, operator_blueprint, require_operator, response_for_active_operator
from .security import add_security_headers, csrf_token, validate_csrf, validate_request_host


def create_app(
    *,
    settings: Settings | None = None,
    env_file: Path = Path(".env"),
    testing: bool = False,
    operator_code: str | None = None,
    comparison_limits: ComparisonLimits = DEFAULT_LIMITS,
) -> Flask:
    settings = settings or Settings.from_environment(dotenv_path=env_file)
    settings.validate_for_web()
    if operator_code is not None and (not operator_code.isascii() or not 24 <= len(operator_code) <= 128):
        raise ValueError("The operator sign-in code must contain between 24 and 128 ASCII characters")

    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.testing = testing
    app.secret_key = secrets.token_bytes(32)
    app.config.update(
        SERVER_NAME=f"documenter-{secrets.token_hex(16)}.localhost:{settings.web_port}",
        SESSION_COOKIE_NAME="schoolerp_operator",
        SESSION_COOKIE_DOMAIN=None,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
        SESSION_COOKIE_SECURE=False,
        MAX_CONTENT_LENGTH=1_000_000,
    )
    app.extensions["documenter_operator"] = OperatorAuthority(
        operator_code or secrets.token_urlsafe(24), comparison_limits=comparison_limits,
    )
    app.extensions["documenter_settings"] = settings
    app.extensions["documenter_browser"] = FileBrowser(settings.output_root, settings.git_export_root)
    app.extensions["documenter_jobs"] = JobManager(sensitive_values=(settings.server, settings.username, settings.password))

    from .api import api_blueprint
    from .compare_api import compare_blueprint
    from .routes import pages_blueprint

    app.register_blueprint(operator_blueprint)
    app.register_blueprint(pages_blueprint)
    app.register_blueprint(api_blueprint)
    app.register_blueprint(compare_blueprint)
    app.before_request(validate_request_host)
    app.before_request(require_operator)
    app.before_request(validate_csrf)
    app.after_request(add_security_headers)
    app.after_request(response_for_active_operator)
    app.jinja_env.globals["csrf_token"] = csrf_token
    app.jinja_env.globals.update(product_version=__product_version__, tool_version=__version__)

    @app.errorhandler(PathSecurityError)
    def path_error(exc):
        return render_template("error.html", title="Blocked path", message="The requested local resource is unavailable."), 403

    @app.errorhandler(FileNotFoundError)
    @app.errorhandler(404)
    def not_found(exc):
        return render_template("error.html", title="Not found", message="The requested local resource does not exist."), 404

    @app.errorhandler(400)
    def bad_request(exc):
        return "Request rejected", 400

    @app.errorhandler(403)
    def forbidden(exc):
        return "Action blocked", 403

    @app.errorhandler(500)
    def server_error(exc):
        if g.get("operator_session") is None:
            return "Local application error", 500
        return render_template("error.html", title="Local application error", message="The request failed. Review the controlled job log for sanitized details."), 500

    return app


class _DashboardRequestHandler(WSGIRequestHandler):
    def log_request(self, code="-", size="-"):
        # Request targets can include private artifact references.
        self.log("info", "Dashboard response %s", code)


def _open_launch_console():
    return open("CONOUT$" if os.name == "nt" else "/dev/tty", "w", encoding="utf-8")


def run_web(env_file: Path = Path(".env"), *, auto_open: bool = True) -> int:
    settings = Settings.from_environment(dotenv_path=env_file)
    settings.validate_for_web()
    try:
        console = _open_launch_console()
    except OSError:
        print("Start the dashboard from an interactive console.", file=sys.stderr)
        return 1

    with console as launch_console:
        operator_code = secrets.token_urlsafe(24)
        app = create_app(settings=settings, operator_code=operator_code)
        url = f"http://{app.config['SERVER_NAME']}/login"
        with make_server(
            settings.web_host,
            settings.web_port,
            app,
            threaded=True,
            request_handler=_DashboardRequestHandler,
        ) as server:
            print(f"Dashboard address: {url}\nDashboard sign-in code: {operator_code}", file=launch_console, flush=True)
            del operator_code
            if auto_open and settings.web_auto_open_browser:
                threading.Timer(0.8, lambda: webbrowser.open(url)).start()
            server.serve_forever()
    return 0
