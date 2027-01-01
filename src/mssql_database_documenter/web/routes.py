"""Human-facing pages; all state-changing work remains in controlled APIs."""

from __future__ import annotations

from contextlib import ExitStack
from pathlib import Path

from flask import Blueprint, current_app, render_template, request, send_file

from ..csv_contract import CSV_REPRESENTATION
from .renderers import render_artifact


pages_blueprint = Blueprint("pages", __name__)


def _settings(): return current_app.extensions["documenter_settings"]
def _browser(): return current_app.extensions["documenter_browser"]
def _jobs(): return current_app.extensions["documenter_jobs"]


@pages_blueprint.get("/")
def dashboard():
    settings = _settings(); current = _jobs().current()
    output_runs = [run for run in _browser().scan_runs() if run.get("root") == "output"][:8]
    return render_template("dashboard.html", title="Discovery dashboard", configuration=settings.sanitized(), current_job=current.public() if current else None, runs=output_runs)


@pages_blueprint.get("/help")
def help_page():
    return render_template("help.html", title="Help and operator guide")


@pages_blueprint.get("/browser")
def browser():
    root = request.args.get("root", "output"); relative = request.args.get("path", "")
    listing = _browser().list_directory(root, relative, search=request.args.get("search", ""), extension=request.args.get("extension", ""))
    return render_template("browser.html", title=f"{listing['label']} browser", listing=listing)


@pages_blueprint.get("/file")
def file_view():
    root = request.args.get("root", "output"); relative = request.args.get("path", "")
    path = Path(relative.replace(chr(92), "/"))
    with _browser().file(root, relative) as (stream, size):
        rendered = render_artifact(path, stream, size, page=request.args.get("page", 1, type=int), per_page=request.args.get("per_page", 50, type=int), search=request.args.get("search", ""), sort=request.args.get("sort", ""), descending=request.args.get("direction") == "desc")
    return render_template("file_view.html", title=path.name, root=root, relative=relative, rendered=rendered)


def _send_artifact(*, attachment: bool):
    root = request.args.get("root", "output")
    relative = request.args.get("path", "")
    name = Path(relative.replace(chr(92), "/")).name
    with ExitStack() as stack:
        is_csv = Path(name).suffix.casefold() == ".csv"
        stream, size = stack.enter_context(_browser().file(root, relative, spreadsheet=is_csv))
        response = send_file(
            stream, mimetype=None if attachment else "text/plain; charset=utf-8",
            as_attachment=attachment, download_name=name, conditional=False,
        )
        if is_csv:
            response.headers["X-Documenter-CSV-Representation"] = CSV_REPRESENTATION
        response.content_length = size
        try:
            response.make_conditional(request.environ, accept_ranges=True, complete_length=size)
        except Exception:
            response.close()
            raise
        response.direct_passthrough = False
        response.call_on_close(stack.pop_all().close)
        return response


@pages_blueprint.get("/raw")
def raw_file():
    return _send_artifact(attachment=False)


@pages_blueprint.get("/download")
def download_file():
    return _send_artifact(attachment=True)


@pages_blueprint.get("/compare")
def compare_page(): return render_template("compare.html", title="Compare runs", runs=_browser().scan_runs(), enabled=_settings().enable_three_run_comparison)


@pages_blueprint.get("/run")
def run_detail():
    reference = request.args.get("ref", "")
    snapshot = _browser().load_ref(reference)
    checklist_status = "PRESENT" if snapshot.exists("99_Git_Handoff/SAFE_TO_COMMIT_CHECKLIST.md") else "NOT AVAILABLE"
    return render_template("run_detail.html", title=f"Run {snapshot.run_id}", run={**snapshot.summary, "database": snapshot.database, "run_id": snapshot.run_id, "origin": snapshot.origin, "path": reference, "browser_path": reference.partition(":")[2], "safe_to_commit_checklist": checklist_status})
