"""ODBC connection creation; no connection is opened unless explicitly requested."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from .config import Settings
from .redaction import redact_text


class ConnectionCleanupError(RuntimeError):
    """Raised when a connection body succeeded but cleanup did not."""

    def __init__(self, diagnostics: tuple[str, ...]) -> None:
        self.diagnostics = diagnostics
        self.cleanup_diagnostics = diagnostics
        super().__init__("SQL connection cleanup failed: " + " | ".join(diagnostics))


def _odbc_escape(value: str) -> str:
    return "{" + value.replace("}", "}}") + "}"


def build_connection_string(settings: Settings, database: str) -> str:
    settings.validate_for_connection()
    database = settings.require_selected_database(database)
    parts = [
        f"DRIVER={_odbc_escape(settings.driver)}",
        f"SERVER={_odbc_escape(settings.server)}",
        f"DATABASE={_odbc_escape(database)}",
        f"Encrypt={'yes' if settings.encrypt else 'no'}",
        f"TrustServerCertificate={'yes' if settings.trust_server_certificate else 'no'}",
        "ApplicationIntent=ReadOnly",
        "APP=MSSQL Database Documenter",
    ]
    if settings.trusted_connection:
        parts.append("Trusted_Connection=yes")
    else:
        parts.extend((f"UID={_odbc_escape(settings.username)}", f"PWD={_odbc_escape(settings.password)}"))
    return ";".join(parts) + ";"


def _cleanup_diagnostic(
    operation: str, exc: BaseException, settings: Settings,
) -> str:
    message = redact_text(
        exc,
        sensitive_values=(settings.server, settings.username, settings.password),
    )
    return f"{operation} failed ({type(exc).__name__}): {message}"


def _cleanup_connection(
    connection: object, settings: Settings,
) -> tuple[tuple[str, BaseException], ...]:
    """Attempt rollback then close exactly once each, regardless of failures."""
    failures: list[tuple[str, BaseException]] = []
    try:
        connection.rollback()  # type: ignore[attr-defined]
    except BaseException as exc:
        failures.append((_cleanup_diagnostic("rollback", exc, settings), exc))
    try:
        connection.close()  # type: ignore[attr-defined]
    except BaseException as exc:
        failures.append((_cleanup_diagnostic("close", exc, settings), exc))
    return tuple(failures)


def _attach_cleanup_diagnostics(
    primary: BaseException, failures: tuple[tuple[str, BaseException], ...],
) -> None:
    diagnostics = tuple(item[0] for item in failures)
    try:
        setattr(primary, "cleanup_diagnostics", diagnostics)
    except (AttributeError, TypeError):
        pass
    for diagnostic in diagnostics:
        try:
            primary.add_note(f"Secondary SQL connection cleanup failure: {diagnostic}")
        except (AttributeError, TypeError):
            break


@contextmanager
def connect(settings: Settings, database: str) -> Iterator[object]:
    """Open one explicitly configured database with autocommit disabled."""
    settings.validate_for_connection()
    database = settings.require_selected_database(database)
    try:
        import pyodbc
    except ImportError as exc:
        raise RuntimeError("pyodbc is required for live connection commands") from exc
    connection = pyodbc.connect(
        build_connection_string(settings, database),
        timeout=settings.query_timeout_seconds,
        autocommit=False,
    )
    primary_error: BaseException | None = None
    try:
        # Cleanup protection begins immediately after acquisition. In
        # particular, timeout assignment is inside this protected region.
        connection.timeout = settings.query_timeout_seconds
        yield connection
    except BaseException as exc:
        primary_error = exc
        raise
    finally:
        failures = _cleanup_connection(connection, settings)
        if failures:
            if primary_error is not None:
                _attach_cleanup_diagnostics(primary_error, failures)
            else:
                interrupt = next(
                    (error for _diagnostic, error in failures if not isinstance(error, Exception)),
                    None,
                )
                if interrupt is not None:
                    secondary = tuple(item for item in failures if item[1] is not interrupt)
                    _attach_cleanup_diagnostics(interrupt, secondary)
                    raise interrupt
                raise ConnectionCleanupError(tuple(item[0] for item in failures)) from None
