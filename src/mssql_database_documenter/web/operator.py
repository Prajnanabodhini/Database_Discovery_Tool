"""One locally provisioned operator and one active browser session per launch."""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import secrets
import threading
from time import monotonic

from flask import Blueprint, current_app, g, jsonify, redirect, render_template, request, session, url_for

from ..comparison.budgets import DEFAULT_LIMITS, ComparisonLimits
from .comparison_cache import ComparisonCache
from .security import csrf_token


_SESSION_IDLE_SECONDS = 30 * 60
_SESSION_ABSOLUTE_SECONDS = 8 * 60 * 60
_SIGN_IN_CODE_SECONDS = 8 * 60 * 60
_PUBLIC_STATIC = frozenset({"css/app.css", "js/session.js"})
_SESSION_KEY = "operator_session_id"


@dataclass(eq=False, slots=True)
class OperatorSession:
    identifier: str = field(repr=False)
    started_at: float
    last_request_at: float
    comparisons: ComparisonCache = field(repr=False)


class OperatorAuthority:
    def __init__(self, sign_in_code: str, *, comparison_limits: ComparisonLimits = DEFAULT_LIMITS) -> None:
        self._code_digest = hashlib.sha256(sign_in_code.encode("utf-8")).digest()
        self._code_expires_at = monotonic() + _SIGN_IN_CODE_SECONDS
        self.comparison_limits = comparison_limits
        self._current: OperatorSession | None = None
        self._lock = threading.Lock()

    def sign_in(self, supplied_code: str) -> OperatorSession | None:
        if not supplied_code.isascii() or len(supplied_code) > 128:
            return None
        digest = hashlib.sha256(supplied_code.encode("utf-8")).digest()
        with self._lock:
            now = monotonic()
            if now >= self._code_expires_at or not secrets.compare_digest(self._code_digest, digest):
                return None
            self._revoke_current()
            self._current = OperatorSession(secrets.token_urlsafe(32), now, now, ComparisonCache(self.comparison_limits))
            return self._current

    def active_session(self, identifier: object, *, touch: bool = False) -> OperatorSession | None:
        with self._lock:
            current = self._current
            if current is None:
                return None
            now = monotonic()
            if (
                now - current.started_at >= _SESSION_ABSOLUTE_SECONDS
                or now - current.last_request_at >= _SESSION_IDLE_SECONDS
            ):
                self._revoke_current()
                return None
            if identifier != current.identifier:
                return None
            if touch:
                current.last_request_at = now
            return current

    def sign_out(self, current: OperatorSession) -> None:
        with self._lock:
            if self._current is current:
                self._revoke_current()

    def _revoke_current(self) -> None:
        if self._current is not None:
            self._current.comparisons.revoke()
            self._current = None


operator_blueprint = Blueprint("operator", __name__)


def _authority() -> OperatorAuthority:
    return current_app.extensions["documenter_operator"]


def _sign_in_required():
    if request.path == "/api" or request.path.startswith("/api/"):
        return jsonify({"error": "Sign-in required"}), 401
    if request.method in {"GET", "HEAD"}:
        return redirect(url_for("operator.login"), code=303)
    return "Sign-in required", 401


def require_operator():
    if request.endpoint == "operator.login" and request.method in {"GET", "HEAD", "POST"}:
        return None
    if (
        request.endpoint == "static"
        and request.method in {"GET", "HEAD"}
        and (request.view_args or {}).get("filename") in _PUBLIC_STATIC
    ):
        return None
    operator = _authority().active_session(session.get(_SESSION_KEY), touch=True)
    if operator is None:
        return _sign_in_required()
    g.operator_session = operator
    return None


def response_for_active_operator(response):
    """Drop a private response if authorization ended while it was prepared."""
    operator = g.get("operator_session")
    if operator is not None and _authority().active_session(operator.identifier) is None:
        response.close()
        return current_app.make_response(_sign_in_required())
    return response


@operator_blueprint.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        operator = _authority().sign_in(request.form.get("code", ""))
        if operator is None:
            return render_template("login.html", sign_in_failed=True), 401
        session.clear()
        session[_SESSION_KEY] = operator.identifier
        csrf_token()
        return redirect(url_for("pages.dashboard"), code=303)
    return render_template("login.html")


@operator_blueprint.post("/logout")
def logout():
    _authority().sign_out(g.pop("operator_session"))
    session.clear()
    return redirect(url_for("operator.login"), code=303)
