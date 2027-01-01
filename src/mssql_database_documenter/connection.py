"""ODBC connection creation; no connection is opened unless explicitly requested."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator, Mapping, Sequence

from .config import Settings
from .queries import get_query
from .safety import ReadOnlyCursor


class ConnectionCleanupError(RuntimeError):
    """Raised when a connection body succeeded but cleanup did not."""

    def __init__(self, diagnostics: tuple[str, ...]) -> None:
        self.diagnostics = diagnostics
        self.cleanup_diagnostics = diagnostics
        super().__init__("SQL connection cleanup failed: " + " | ".join(diagnostics))


class ConnectionTransportError(RuntimeError):
    """A public connection error without the driver's diagnostic text."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def require_observed_database(database: str, rows: Sequence[Mapping[str, object]]) -> None:
    """Confirm the server reports the exact selected database before further reads."""
    if len(rows) != 1 or rows[0].get("database_name") != database:
        raise ConnectionTransportError("MSSQL_DATABASE_IDENTITY_MISMATCH")


def read_connection_identity(cursor: ReadOnlyCursor, database: str) -> list[dict[str, object]]:
    cursor.execute(get_query("connection_identity").sql)
    fields = [description[0] for description in cursor.description]
    if fields.count("database_name") != 1 or len(set(fields)) != len(fields):
        raise ConnectionTransportError("MSSQL_DATABASE_IDENTITY_MISMATCH")
    rows = [dict(zip(fields, row, strict=True)) for row in cursor.fetchall()]
    require_observed_database(database, rows)
    return rows


def _odbc_escape(value: str) -> str:
    return "{" + value.replace("}", "}}") + "}"


def build_connection_string(settings: Settings, database: str) -> str:
    driver, endpoint = settings.validate_for_connection()
    database = settings.require_selected_database(database)
    parts = [
        f"DRIVER={_odbc_escape(driver)}",
        f"SERVER={_odbc_escape(endpoint)}",
        f"DATABASE={_odbc_escape(database)}",
        "Encrypt=yes",
        "TrustServerCertificate=no",
        "ConnectRetryCount=0",
        "ApplicationIntent=ReadOnly",
        "APP=MSSQL Database Documenter",
    ]
    if settings.trusted_connection:
        parts.append("Trusted_Connection=yes")
    else:
        parts.extend((f"UID={_odbc_escape(settings.username)}", f"PWD={_odbc_escape(settings.password)}"))
    return ";".join(parts) + ";"


def _connection_failure_code(exc: Exception) -> str:
    state = exc.args[0] if exc.args and isinstance(exc.args[0], str) else ""
    diagnostic = str(exc).casefold()
    if state in {"IM002", "IM003"}:
        return "MSSQL_ODBC_DRIVER_UNAVAILABLE"
    if any(marker in diagnostic for marker in (
        "certificate chain", "certificate verify failed", "certificate validation failed",
        "certificate name mismatch", "hostname mismatch", "target principal name is incorrect",
        "certificate has expired", "self-signed certificate",
        "0x80090325", "0x80090322", "0x800b0109", "0x800b010f", "0x800b0101",
    )):
        return "MSSQL_TLS_CERTIFICATE_FAILED"
    if "ssl provider" in diagnostic or "tls handshake" in diagnostic:
        return "MSSQL_TLS_NEGOTIATION_FAILED"
    if state == "28000":
        return "MSSQL_AUTHENTICATION_FAILED"
    if state in {"HYT00", "HYT01"}:
        return "MSSQL_CONNECTION_TIMEOUT"
    return "MSSQL_CONNECTION_FAILED"


def _open_connection(connection_string: str, timeout: int) -> object:
    try:
        import pyodbc
    except ImportError:
        raise ConnectionTransportError("MSSQL_ODBC_DEPENDENCY_UNAVAILABLE") from None

    try:
        return pyodbc.connect(connection_string, timeout=timeout, autocommit=False)
    except Exception as exc:
        code = _connection_failure_code(exc)
    # The native exception may contain the connection string and credentials.
    raise ConnectionTransportError(code)


def _set_query_timeout(connection: object, timeout: int) -> None:
    import pyodbc

    try:
        connection.timeout = timeout  # type: ignore[attr-defined]
    except Exception as exc:
        driver_error = getattr(pyodbc, "Error", None)
        if not isinstance(driver_error, type) or not isinstance(exc, driver_error):
            raise
    else:
        return
    raise ConnectionTransportError("MSSQL_QUERY_TIMEOUT_SETUP_FAILED")


def _cleanup_connection(connection: object) -> tuple[tuple[str, BaseException], ...]:
    """Attempt rollback then close exactly once each, regardless of failures."""
    failures: list[tuple[str, BaseException]] = []
    try:
        connection.rollback()  # type: ignore[attr-defined]
    except BaseException as exc:
        failures.append(("rollback failed (MSSQL_ROLLBACK_FAILED)", exc))
    try:
        connection.close()  # type: ignore[attr-defined]
    except BaseException as exc:
        failures.append(("close failed (MSSQL_CLOSE_FAILED)", exc))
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
    connection = _open_connection(build_connection_string(settings, database), settings.query_timeout_seconds)
    primary_error: BaseException | None = None
    try:
        # Cleanup protection begins immediately after acquisition. In
        # particular, timeout assignment is inside this protected region.
        _set_query_timeout(connection, settings.query_timeout_seconds)
        yield connection
    except BaseException as exc:
        primary_error = exc
        raise
    finally:
        failures = _cleanup_connection(connection)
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


def open_read_only_cursor(connection: object) -> ReadOnlyCursor:
    """Obtain a guarded cursor without disclosing ODBC setup diagnostics."""
    try:
        return ReadOnlyCursor(connection.cursor())  # type: ignore[attr-defined]
    except Exception:
        pass
    raise ConnectionTransportError("MSSQL_CURSOR_SETUP_FAILED")


@contextmanager
def connection_probe(connection: object) -> Iterator[ReadOnlyCursor]:
    """Suppress raw driver diagnostics from a Test Connection metadata probe."""
    cursor = open_read_only_cursor(connection)
    try:
        yield cursor
    except ConnectionTransportError:
        raise
    except Exception:
        pass
    else:
        return
    raise ConnectionTransportError("MSSQL_CONNECTION_PROBE_FAILED")
