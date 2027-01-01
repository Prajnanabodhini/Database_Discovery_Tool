"""Production-style operator authorization tests using synthetic data only."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from io import StringIO
from threading import Event
from unittest.mock import Mock

import pytest

from mssql_database_documenter.config import ConfigurationError, Settings
from mssql_database_documenter.web import api, app as dashboard_app, compare_api, operator

from test_web_app import write_run
from web_test_support import (
    TEST_OPERATOR_CODE, csrf_headers, csrf_value, make_operator_app, origin, sign_in, signed_in_client,
)


_READ = frozenset({"GET", "HEAD", "OPTIONS"})
_POST = frozenset({"POST", "OPTIONS"})
_ROUTES = {
    "/": _READ,
    "/api/compare": _POST,
    "/api/compare/<comparison_id>": _READ,
    "/api/config": _READ,
    "/api/file": _READ,
    "/api/files": _READ,
    "/api/git-export": _POST,
    "/api/jobs/<action>": _POST,
    "/api/jobs/<job_id>": _READ,
    "/api/jobs/<job_id>/events": _READ,
    "/api/jobs/cancel": _POST,
    "/api/jobs/current": _READ,
    "/api/jobs/start": _POST,
    "/api/runs": _READ,
    "/browser": _READ,
    "/compare": _READ,
    "/download": _READ,
    "/file": _READ,
    "/help": _READ,
    "/login": _READ | _POST,
    "/logout": _POST,
    "/raw": _READ,
    "/run": _READ,
    "/static/<path:filename>": _READ,
}
_PATH_SAMPLES = {
    "<action>": "regenerate-reports",
    "<comparison_id>": "fixture-comparison",
    "<job_id>": "fixture-job",
    "<path:filename>": "js/dashboard.js",
}


@pytest.fixture
def settings(tmp_path):
    return Settings(
        databases=("FixtureDb",),
        output_root=tmp_path / "output",
        git_export_root=tmp_path / "git_export",
        web_auto_open_browser=False,
    )


@pytest.fixture
def app(settings):
    return make_operator_app(settings=settings, testing=False)


def test_route_inventory_enforces_default_denial_before_private_work(app, monkeypatch, settings):
    registered = {rule.rule: frozenset(rule.methods) for rule in app.url_map.iter_rules()}
    assert registered == _ROUTES
    browser = Mock()
    jobs = Mock()
    monkeypatch.setitem(app.extensions, "documenter_browser", browser)
    monkeypatch.setitem(app.extensions, "documenter_jobs", jobs)
    driver, discovery, regeneration, publication, worker = [Mock() for _ in range(5)]
    monkeypatch.setattr(api, "connect", driver)
    monkeypatch.setattr(api, "run_all", discovery)
    monkeypatch.setattr(api, "regenerate_reports", regeneration)
    monkeypatch.setattr(api, "create_git_export", publication)
    monkeypatch.setattr(compare_api, "compare_run_paths_isolated", worker)

    @app.route("/future-private", methods=["GET", "POST"])
    def future_private():
        pytest.fail("Future private route ran without authorization")

    client = app.test_client()
    login = client.get("/login")
    assert login.status_code == 200
    assert b"Sign in to MSSQL Documenter" in login.data
    assert b"FixtureDb" not in login.data and TEST_OPERATOR_CODE.encode() not in login.data
    assert client.head("/login").status_code == 200
    assert client.options("/login").status_code == 401
    public_assets = ("/static/css/app.css", "/static/js/session.js")
    for asset in public_assets:
        assert client.get(asset).status_code == 200
        assert client.head(asset).status_code == 200
        assert client.options(asset).status_code == 401

    for rule, methods in registered.items():
        if rule == "/login":
            continue
        path = rule
        for variable, sample in _PATH_SAMPLES.items():
            path = path.replace(variable, sample)
        for method in methods:
            response = client.open(path, method=method, headers=csrf_headers(client))
            if rule.startswith("/api/"):
                assert response.status_code == 401, (method, rule)
                if method != "HEAD":
                    assert response.get_json() == {"error": "Sign-in required"}
            elif method in {"GET", "HEAD"}:
                assert (response.status_code, response.location) == (303, "/login"), (method, rule)
            else:
                assert response.status_code == 401, (method, rule)

    for path, method in (
        ("/future-private", "GET"), ("/future-private", "POST"),
        ("/api/jobs/metadata", "POST"), ("/api/jobs/full-readonly", "POST"),
        ("/api/jobs/test-connection", "POST"), ("/api/jobs/dry-run", "POST"),
        ("/api/unknown", "GET"),
    ):
        response = client.open(path, method=method, headers=csrf_headers(client))
        assert response.status_code in {303, 401}, (method, path)
    assert browser.mock_calls == jobs.mock_calls == []
    for external in (driver, discovery, regeneration, publication, worker):
        external.assert_not_called()
    assert not settings.output_root.exists() and not settings.git_export_root.exists()


@pytest.mark.parametrize("testing", [False, True])
def test_test_flag_preserves_auth_and_strict_origin_and_csrf(settings, testing):
    app = make_operator_app(settings=settings, testing=testing)
    client = app.test_client()
    assert client.get("/api/config").status_code == 401
    assert client.get("/login", headers={"Host": "127.0.0.1:8765"}).status_code == 400
    assert client.get("/login", headers={"Host": "documenter-other.localhost:8765"}).status_code == 400
    assert client.get("/login", headers={"Host": app.config["SERVER_NAME"].replace(":8765", ":8766")}).status_code == 400
    assert client.get("/login").status_code == 200
    token = csrf_value(client)
    supplied = {"code": TEST_OPERATOR_CODE}
    assert client.post("/login", data=supplied, headers={"X-CSRF-Token": token}).status_code == 403
    assert client.post("/login", data=supplied, headers={"Origin": origin(client)}).status_code == 403
    assert client.post("/login", data=supplied, headers={
        "Origin": origin(client), "X-CSRF-Token": "invalid",
    }).status_code == 403
    assert client.post("/login", data=supplied, headers={
        "Origin": "http://another.localhost:8765", "X-CSRF-Token": token,
    }).status_code == 403
    assert client.post("/login", data=supplied, headers={
        **csrf_headers(client), "Sec-Fetch-Site": "cross-site",
    }).status_code == 403
    failed = client.post("/login", data={"code": "invalid-fixture"}, headers=csrf_headers(client))
    assert failed.status_code == 401
    assert b"invalid-fixture" not in failed.data
    assert client.get("/api/config").status_code == 401
    assert sign_in(client).status_code == 303
    assert client.get("/api/config").status_code == 200
    for path in ("/api/jobs/dry-run", "/logout"):
        assert client.post(path, headers={"Origin": origin(client), "X-CSRF-Token": token}).status_code == 403
        assert client.post(path, headers={"X-CSRF-Token": csrf_value(client)}).status_code == 403


def test_console_code_cookie_csrf_rotation_and_replayed_logout_session(app):
    client = app.test_client()
    initial = client.get("/login")
    old_csrf = csrf_value(client)
    success = sign_in(client)
    assert success.location == "/"
    assert csrf_value(client) != old_csrf
    assert "HttpOnly" in success.headers["Set-Cookie"]
    assert "SameSite=Strict" in success.headers["Set-Cookie"]
    assert "Path=/" in success.headers["Set-Cookie"]
    assert "Domain=" not in success.headers["Set-Cookie"]
    for response in (initial, success, client.get("/")):
        assert TEST_OPERATOR_CODE not in response.get_data(as_text=True)
        assert all(TEST_OPERATOR_CODE not in value for value in response.headers.values())
        assert response.headers["Referrer-Policy"] == "no-referrer"
        assert response.headers["Cache-Control"] == "no-store"

    cookie_name = app.config["SESSION_COOKIE_NAME"]
    hostname = app.config["SERVER_NAME"].split(":")[0]
    cookie = client.get_cookie(cookie_name, domain=hostname)
    assert cookie is not None
    assert client.post("/logout", headers=csrf_headers(client)).location == "/login"
    assert client.get_cookie(cookie_name, domain=hostname) is None

    replay = app.test_client()
    replay.set_cookie(cookie_name, cookie.value, domain=hostname)
    assert replay.get("/api/config").status_code == 401
    assert client.get("/api/config").status_code == 401
    assert sign_in(client).status_code == 303


def test_idle_expiry_revokes_session_and_allows_valid_new_login(settings, monkeypatch):
    now = [0]
    monkeypatch.setattr(operator, "monotonic", lambda: now[0])
    client = signed_in_client(make_operator_app(settings=settings, testing=False))
    now[0] = 1799
    assert client.get("/api/config").status_code == 200
    now[0] += 1800
    assert client.get("/api/config").status_code == 401
    assert sign_in(client).status_code == 303


def test_session_absolute_expiry_and_launch_code_deadline(settings, monkeypatch):
    now = [0]
    monkeypatch.setattr(operator, "monotonic", lambda: now[0])
    client = signed_in_client(make_operator_app(settings=settings, testing=False))
    for now[0] in range(1700, 28800, 1700):
        assert client.get("/api/config").status_code == 200
    now[0] = 28800
    assert client.get("/api/config").status_code == 401
    assert sign_in(client).status_code == 401


def test_production_operator_smoke_scopes_real_comparison_to_its_session(app, settings):
    first_run = write_run(settings.output_root, "01", "FixtureDb")
    write_run(settings.output_root, "02", "FixtureDb")
    client = signed_in_client(app)
    assert client.get("/").status_code == 200
    relative = next(first_run.glob("01_Executive_Summary/*.md")).relative_to(settings.output_root).as_posix()
    for route in ("/file", "/raw", "/download", "/api/file"):
        assert client.get(route, query_string={"root": "output", "path": relative}).status_code == 200
    assert client.get("/api/files", query_string={"root": "output", "path": relative.rsplit("/", 1)[0]}).status_code == 200
    runs = client.get("/api/runs").get_json()["runs"]
    response = client.post(
        "/api/compare", json={"runs": [run["ref"] for run in runs]},
        headers=csrf_headers(client),
    )
    assert response.status_code == 200
    comparison_id = response.get_json()["id"]
    endpoint = f"/api/compare/{comparison_id}"
    assert client.get(endpoint).status_code == 200

    dry_run = client.post("/api/jobs/dry-run", json={"database": "FixtureDb"}, headers=csrf_headers(client))
    assert dry_run.status_code == 202
    job = app.extensions["documenter_jobs"].wait(dry_run.get_json()["id"])
    assert job.status == "COMPLETED" and job.result["connection_attempted"] is False

    other = app.test_client()
    assert other.get(endpoint).status_code == 401
    assert sign_in(other).status_code == 303
    assert client.get(endpoint).status_code == 401
    expired = other.get(endpoint)
    missing = other.get("/api/compare/unused-id")
    assert expired.status_code == missing.status_code == 404
    assert expired.get_json() == missing.get_json()


def test_reauthentication_recovers_current_job_and_denies_stale_ids(app, monkeypatch):
    finish = Event()
    started = Event()

    def controlled_job(job, update):
        started.set()
        assert finish.wait(5)
        return {"warning_count": 0}

    with monkeypatch.context() as mock:
        mock.setattr(api, "_target", lambda action, settings: controlled_job)
        old_client = signed_in_client(app)
        response = old_client.post("/api/jobs/start", json={"action": "dry-run"}, headers=csrf_headers(old_client))
        assert response.status_code == 202
        job_id = response.get_json()["id"]
        try:
            assert started.wait(5)
            client = signed_in_client(app)
            assert old_client.get(f"/api/jobs/{job_id}/events").status_code == 401
            assert client.get("/api/jobs/current").get_json()["id"] == job_id
            assert client.get(f"/api/jobs/{job_id}/events").get_json()["id"] == job_id
            duplicate = client.post("/api/jobs/dry-run", headers=csrf_headers(client))
            assert duplicate.status_code == 409
            assert client.post("/api/jobs/cancel", headers=csrf_headers(client)).status_code == 200
        finally:
            finish.set()
        assert app.extensions["documenter_jobs"].wait(job_id).status == "CANCELLED"

    next_job = client.post("/api/jobs/dry-run", headers=csrf_headers(client))
    assert next_job.status_code == 202
    app.extensions["documenter_jobs"].wait(next_job.get_json()["id"])
    stale = client.get(f"/api/jobs/{job_id}")
    unknown = client.get("/api/jobs/unknown")
    assert stale.status_code == unknown.status_code == 404
    assert stale.get_json() == unknown.get_json()


def test_inflight_private_response_is_withheld_after_session_replacement(app):
    replacement = app.test_client()

    @app.get("/inflight-fixture")
    def inflight_fixture():
        with ThreadPoolExecutor(max_workers=1) as executor:
            assert executor.submit(sign_in, replacement).result(timeout=5).status_code == 303
        return "synthetic private response"

    original = signed_in_client(app)
    response = original.get("/inflight-fixture")
    assert (response.status_code, response.location) == (303, "/login")
    assert b"synthetic private response" not in response.data


def test_launcher_console_only_code_loopback_and_unique_host(tmp_path, monkeypatch, capsys):
    console = StringIO()
    server = Mock()
    start_server = Mock(return_value=nullcontext(server))
    launch_browser = Mock()
    timer = Mock()
    monkeypatch.setattr(dashboard_app, "_open_launch_console", lambda: nullcontext(console))
    monkeypatch.setattr(dashboard_app, "make_server", start_server)
    monkeypatch.setattr(dashboard_app.threading, "Timer", timer)
    monkeypatch.setattr(dashboard_app.webbrowser, "open", launch_browser)
    monkeypatch.setattr(dashboard_app.secrets, "token_urlsafe", lambda length: TEST_OPERATOR_CODE)
    config = tmp_path / "synthetic.env"
    config.write_text("WEB_HOST=127.0.0.1\n", encoding="utf-8")
    assert dashboard_app.run_web(config) == 0
    host, port, app = start_server.call_args.args
    assert (host, port) == ("127.0.0.1", 8765)
    assert start_server.call_args.kwargs["threaded"] is True
    server.serve_forever.assert_called_once_with()
    callback = timer.call_args.args[1]
    callback()
    address = f"http://{app.config['SERVER_NAME']}/login"
    launch_browser.assert_called_once_with(address)
    assert address in console.getvalue() and TEST_OPERATOR_CODE in console.getvalue()
    assert TEST_OPERATOR_CODE not in address
    captured = capsys.readouterr()
    assert TEST_OPERATOR_CODE not in captured.out + captured.err

    request_handler = object.__new__(dashboard_app._DashboardRequestHandler)
    request_handler.requestline = "GET /synthetic-reference HTTP/1.1"
    request_handler.log = Mock()
    request_handler.log_request(200)
    request_handler.log.assert_called_once_with("info", "Dashboard response %s", 200)

    assert dashboard_app.run_web(config, auto_open=False) == 0
    second_app = start_server.call_args.args[2]
    assert app.config["SERVER_NAME"] != second_app.config["SERVER_NAME"]
    assert app.secret_key != second_app.secret_key

    monkeypatch.setattr(dashboard_app, "_open_launch_console", Mock(side_effect=OSError))
    start_server.reset_mock()
    assert dashboard_app.run_web(config) == 1
    start_server.assert_not_called()
    assert "interactive console" in capsys.readouterr().err


@pytest.mark.parametrize("host, port", [("0.0.0.0", 8765), ("127.0.0.1", 0)])
def test_non_loopback_or_invalid_port_is_rejected(host, port):
    with pytest.raises(ConfigurationError):
        make_operator_app(settings=Settings(web_host=host, web_port=port), testing=False)
