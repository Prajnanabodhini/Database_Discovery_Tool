"""Environment-backed configuration with secret-safe diagnostics."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from ipaddress import IPv6Address
import os
from pathlib import Path
import re
from typing import Mapping


class ConfigurationError(ValueError):
    """Raised when required or invalid configuration is encountered."""


class TransportConfigurationError(ConfigurationError):
    def __init__(self, code: str, message: str) -> None:
        self.code = code
        super().__init__(f"{code}. {message}")


_SQL_DRIVERS = {
    name.casefold(): name for name in ("ODBC Driver 17 for SQL Server", "ODBC Driver 18 for SQL Server")
}
_SQL_HOSTNAME = re.compile(r"[A-Za-z0-9_](?:[A-Za-z0-9_.-]*[A-Za-z0-9_])?\.?")
_SQL_INSTANCE_NAME = re.compile(r"[A-Za-z0-9_$-]+")


def _sql_tcp_endpoint(server: str) -> str:
    value = server.strip()
    if value[:4].casefold() == "tcp:":
        value = value[4:]
    address, port_separator, port = value.partition(",")
    host, instance_separator, instance = address.partition("\\")
    if ":" in host:
        try:
            IPv6Address(host.removeprefix("[").removesuffix("]"))
            valid_host = host.startswith("[") == host.endswith("]") and "%" not in host
        except ValueError:
            valid_host = False
    else:
        valid_host = bool(_SQL_HOSTNAME.fullmatch(host))
    valid_port = not port_separator or bool(re.fullmatch(r"[0-9]{1,5}", port) and 1 <= int(port) <= 65535)
    valid_instance = not instance_separator or bool(_SQL_INSTANCE_NAME.fullmatch(instance))
    if not valid_host or not valid_port or not valid_instance:
        raise TransportConfigurationError(
            "MSSQL_TCP_ENDPOINT_REQUIRED", "Use a TCP hostname or address with an optional instance or port.",
        )
    return f"tcp:{value}"


TRUE_VALUES = frozenset({"1", "true", "yes", "on"})
FALSE_VALUES = frozenset({"0", "false", "no", "off"})
VALID_MODES = frozenset({"metadata", "metadata+logic", "safe-profile", "full-readonly"})
VALID_GIT_EXPORT_SAMPLE_POLICIES = frozenset({"exclude", "masked_only"})
VALID_GIT_EXPORT_PROFILE_VALUE_POLICIES = frozenset({"mask_unknown_text", "aggregate_only"})
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


def _parse_bool(value: str, name: str) -> bool:
    normalized = value.strip().lower()
    if normalized in TRUE_VALUES:
        return True
    if normalized in FALSE_VALUES:
        return False
    raise ConfigurationError(f"{name} must be true/false, yes/no, on/off, or 1/0")


def _parse_int(value: str, name: str, *, minimum: int = 0) -> int:
    try:
        result = int(value.strip())
    except ValueError as exc:
        raise ConfigurationError(f"{name} must be an integer") from exc
    if result < minimum:
        raise ConfigurationError(f"{name} must be at least {minimum}")
    return result


def _read_dotenv(path: Path) -> dict[str, str]:
    """Read a small, predictable dotenv subset without requiring dependencies."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ConfigurationError(f"Invalid .env line {line_number}: expected NAME=value")
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if value and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        values[key] = value
    return values


def _get(source: Mapping[str, str], name: str, default: str = "") -> str:
    value = source.get(name, default)
    return value if value is not None else default


def _validate_database_name(value: object, *, configured: bool) -> str:
    if not isinstance(value, str):
        raise ConfigurationError("Configured database selection is malformed")
    clean = value.strip()
    if not clean or len(clean) > 128 or any(ord(char) < 32 for char in clean):
        raise ConfigurationError("Configured database selection is malformed")
    if configured and clean != value:
        raise ConfigurationError("Configured database names must be normalized at the input boundary")
    return clean


def _validate_database_tuple(values: tuple[str, ...], *, configured: bool) -> tuple[str, ...]:
    normalized = tuple(_validate_database_name(value, configured=configured) for value in values)
    if len(normalized) != len(set(normalized)):
        raise ConfigurationError("Configured database names must be exactly unique")
    return normalized


@dataclass(frozen=True, slots=True)
class Settings:
    server: str = field(default="", repr=False)
    databases: tuple[str, ...] = ()
    configured_databases: tuple[str, ...] = ()
    driver: str = field(default="ODBC Driver 18 for SQL Server", repr=False)
    trusted_connection: bool = True
    username: str = field(default="", repr=False)
    password: str = field(default="", repr=False)
    encrypt: bool = True
    trust_server_certificate: bool = False
    query_timeout_seconds: int = 60
    discovery_mode: str = "metadata+logic"
    profile_sample_rows: int = 100
    profile_include_sample_data: bool = True
    profile_mask_sensitive_data: bool = True
    profile_exact_row_counts: bool = False
    profile_exact_row_count_threshold: int = 100_000
    profile_distinct_values: bool = True
    profile_max_distinct_values: int = 50
    profile_large_table_threshold: int = 1_000_000
    sample_tables: bool = True
    sample_views: bool = True
    sample_large_tables: bool = True
    sample_row_limit: int = 100
    full_readonly_sample_row_limit: int = 500
    full_readonly_profile_threshold: int = 5_000_000
    full_readonly_exact_count_threshold: int = 500_000
    full_readonly_relationship_threshold: int = 5_000_000
    full_readonly_low_cardinality_limit: int = 200
    full_readonly_extended_validation: bool = True
    discover_sql_agent_jobs: bool = False
    sql_agent_approved_database: str = ""
    sql_agent_approved_principal_sha256: str = ""
    sql_agent_approve_static_lineage: bool = False
    sql_agent_requested: bool = False
    discover_security_metadata: bool = False
    output_root: Path = Path("output")
    git_export_root: Path = Path("git_export")
    sanitize_server_name: bool = True
    web_host: str = "127.0.0.1"
    web_port: int = 8765
    web_auto_open_browser: bool = True
    max_concurrent_discovery_jobs: int = 1
    enable_three_run_comparison: bool = True
    sensitivity_overrides_file: Path = Path("config/sensitivity_overrides.toml")
    git_export_sample_policy: str = "exclude"
    git_export_profile_value_policy: str = "aggregate_only"
    git_export_value_review_file: Path | None = None

    @classmethod
    def from_environment(
        cls,
        *,
        env: Mapping[str, str] | None = None,
        dotenv_path: Path | None = Path(".env"),
    ) -> "Settings":
        merged = dict(_read_dotenv(dotenv_path)) if dotenv_path else {}
        merged.update(dict(os.environ if env is None else env))

        raw_database_list = _get(merged, "MSSQL_DATABASES")
        database_parts = raw_database_list.split(",") if raw_database_list else []
        if database_parts and any(not item.strip() for item in database_parts):
            raise ConfigurationError("MSSQL_DATABASES contains an empty database name")
        database_list = [item.strip() for item in database_parts]
        single_database = _get(merged, "MSSQL_DATABASE").strip()
        if single_database and database_list:
            raise ConfigurationError("Set MSSQL_DATABASE or MSSQL_DATABASES, not both")
        databases = tuple(database_list or ([single_database] if single_database else []))
        databases = _validate_database_tuple(databases, configured=True)

        mode = _get(merged, "DISCOVERY_MODE", "metadata+logic").strip().lower()
        if mode not in VALID_MODES:
            raise ConfigurationError(f"DISCOVERY_MODE must be one of: {', '.join(sorted(VALID_MODES))}")

        git_export_sample_policy = _get(merged, "GIT_EXPORT_SAMPLE_POLICY", "exclude").strip().casefold()
        if git_export_sample_policy not in VALID_GIT_EXPORT_SAMPLE_POLICIES:
            raise ConfigurationError("GIT_EXPORT_SAMPLE_POLICY must be exclude or masked_only")
        git_export_profile_value_policy = _get(
            merged, "GIT_EXPORT_PROFILE_VALUE_POLICY", "aggregate_only"
        ).strip().casefold()
        if git_export_profile_value_policy not in VALID_GIT_EXPORT_PROFILE_VALUE_POLICIES:
            raise ConfigurationError(
                "GIT_EXPORT_PROFILE_VALUE_POLICY must be mask_unknown_text or aggregate_only; raw is never allowed"
            )

        legacy_sample_enabled = _parse_bool(_get(merged, "PROFILE_INCLUDE_SAMPLE_DATA", "true"), "PROFILE_INCLUDE_SAMPLE_DATA")
        legacy_sample_rows = _parse_int(_get(merged, "PROFILE_SAMPLE_ROWS", "100"), "PROFILE_SAMPLE_ROWS", minimum=1)
        sample_tables = _parse_bool(_get(merged, "SAMPLE_TABLES", str(legacy_sample_enabled)), "SAMPLE_TABLES")
        sample_views = _parse_bool(_get(merged, "SAMPLE_VIEWS", str(legacy_sample_enabled)), "SAMPLE_VIEWS")
        sample_large_tables = _parse_bool(_get(merged, "SAMPLE_LARGE_TABLES", "true"), "SAMPLE_LARGE_TABLES")
        sample_row_limit = _parse_int(_get(merged, "SAMPLE_ROW_LIMIT", str(legacy_sample_rows)), "SAMPLE_ROW_LIMIT", minimum=1)

        review_path = _get(merged, "GIT_EXPORT_VALUE_REVIEW_FILE").strip()
        return cls(
            server=_get(merged, "MSSQL_SERVER").strip(),
            databases=databases,
            configured_databases=databases,
            driver=_get(merged, "MSSQL_DRIVER", "ODBC Driver 18 for SQL Server").strip(),
            trusted_connection=_parse_bool(_get(merged, "MSSQL_TRUSTED_CONNECTION", "true"), "MSSQL_TRUSTED_CONNECTION"),
            username=_get(merged, "MSSQL_USERNAME").strip(),
            password=_get(merged, "MSSQL_PASSWORD"),
            encrypt=_parse_bool(_get(merged, "MSSQL_ENCRYPT", "yes"), "MSSQL_ENCRYPT"),
            trust_server_certificate=_parse_bool(_get(merged, "MSSQL_TRUST_SERVER_CERTIFICATE", "no"), "MSSQL_TRUST_SERVER_CERTIFICATE"),
            query_timeout_seconds=_parse_int(_get(merged, "MSSQL_QUERY_TIMEOUT_SECONDS", "60"), "MSSQL_QUERY_TIMEOUT_SECONDS", minimum=1),
            discovery_mode=mode,
            profile_sample_rows=sample_row_limit,
            profile_include_sample_data=sample_tables or sample_views,
            profile_mask_sensitive_data=_parse_bool(_get(merged, "PROFILE_MASK_SENSITIVE_DATA", "true"), "PROFILE_MASK_SENSITIVE_DATA"),
            profile_exact_row_counts=_parse_bool(_get(merged, "PROFILE_EXACT_ROW_COUNTS", "false"), "PROFILE_EXACT_ROW_COUNTS"),
            profile_exact_row_count_threshold=_parse_int(_get(merged, "PROFILE_EXACT_ROW_COUNT_THRESHOLD", "100000"), "PROFILE_EXACT_ROW_COUNT_THRESHOLD", minimum=1),
            profile_distinct_values=_parse_bool(_get(merged, "PROFILE_DISTINCT_VALUES", "true"), "PROFILE_DISTINCT_VALUES"),
            profile_max_distinct_values=_parse_int(_get(merged, "PROFILE_MAX_DISTINCT_VALUES", "50"), "PROFILE_MAX_DISTINCT_VALUES", minimum=1),
            profile_large_table_threshold=_parse_int(_get(merged, "PROFILE_LARGE_TABLE_THRESHOLD", "1000000"), "PROFILE_LARGE_TABLE_THRESHOLD", minimum=1),
            sample_tables=sample_tables,
            sample_views=sample_views,
            sample_large_tables=sample_large_tables,
            sample_row_limit=sample_row_limit,
            full_readonly_sample_row_limit=_parse_int(_get(merged, "FULL_READONLY_SAMPLE_ROW_LIMIT", "500"), "FULL_READONLY_SAMPLE_ROW_LIMIT", minimum=1),
            full_readonly_profile_threshold=_parse_int(_get(merged, "FULL_READONLY_PROFILE_THRESHOLD", "5000000"), "FULL_READONLY_PROFILE_THRESHOLD", minimum=1),
            full_readonly_exact_count_threshold=_parse_int(_get(merged, "FULL_READONLY_EXACT_COUNT_THRESHOLD", "500000"), "FULL_READONLY_EXACT_COUNT_THRESHOLD", minimum=1),
            full_readonly_relationship_threshold=_parse_int(_get(merged, "FULL_READONLY_RELATIONSHIP_THRESHOLD", "5000000"), "FULL_READONLY_RELATIONSHIP_THRESHOLD", minimum=1),
            full_readonly_low_cardinality_limit=_parse_int(_get(merged, "FULL_READONLY_LOW_CARDINALITY_LIMIT", "200"), "FULL_READONLY_LOW_CARDINALITY_LIMIT", minimum=1),
            full_readonly_extended_validation=_parse_bool(_get(merged, "FULL_READONLY_EXTENDED_VALIDATION", "true"), "FULL_READONLY_EXTENDED_VALIDATION"),
            discover_sql_agent_jobs=_parse_bool(_get(merged, "DISCOVER_SQL_AGENT_JOBS", "false"), "DISCOVER_SQL_AGENT_JOBS"),
            sql_agent_approved_database=_get(merged, "SQL_AGENT_APPROVED_DATABASE").strip(),
            sql_agent_approved_principal_sha256=_get(merged, "SQL_AGENT_APPROVED_PRINCIPAL_SHA256").strip().upper(),
            sql_agent_approve_static_lineage=_parse_bool(
                _get(merged, "SQL_AGENT_APPROVE_STATIC_LINEAGE", "false"), "SQL_AGENT_APPROVE_STATIC_LINEAGE",
            ),
            discover_security_metadata=_parse_bool(_get(merged, "DISCOVER_SECURITY_METADATA", "false"), "DISCOVER_SECURITY_METADATA"),
            output_root=Path(_get(merged, "OUTPUT_ROOT", "output")),
            git_export_root=Path(_get(merged, "GIT_EXPORT_ROOT", "git_export")),
            sanitize_server_name=_parse_bool(_get(merged, "SANITIZE_SERVER_NAME", "true"), "SANITIZE_SERVER_NAME"),
            web_host=_get(merged, "WEB_HOST", "127.0.0.1").strip(),
            web_port=_parse_int(_get(merged, "WEB_PORT", "8765"), "WEB_PORT", minimum=1),
            web_auto_open_browser=_parse_bool(_get(merged, "WEB_AUTO_OPEN_BROWSER", "true"), "WEB_AUTO_OPEN_BROWSER"),
            max_concurrent_discovery_jobs=_parse_int(_get(merged, "MAX_CONCURRENT_DISCOVERY_JOBS", "1"), "MAX_CONCURRENT_DISCOVERY_JOBS", minimum=1),
            enable_three_run_comparison=_parse_bool(_get(merged, "ENABLE_THREE_RUN_COMPARISON", "true"), "ENABLE_THREE_RUN_COMPARISON"),
            sensitivity_overrides_file=Path(_get(merged, "SENSITIVITY_OVERRIDES_FILE", "config/sensitivity_overrides.toml")),
            git_export_sample_policy=git_export_sample_policy,
            git_export_profile_value_policy=git_export_profile_value_policy,
            git_export_value_review_file=Path(review_path) if review_path else None,
        )

    def with_database_override(self, database: object | None) -> "Settings":
        allowlist = self.database_allowlist()
        if database is None:
            selected = self.selected_databases()
            return replace(self, databases=selected, configured_databases=allowlist)
        canonical = self.require_configured_database(database)
        return replace(self, databases=(canonical,), configured_databases=allowlist)

    def database_allowlist(self) -> tuple[str, ...]:
        """Return the immutable configured live-database authorization boundary."""
        raw = self.configured_databases or self.databases
        return _validate_database_tuple(raw, configured=True)

    def require_configured_database(self, database: object) -> str:
        """Resolve one exact configured identity without server enumeration."""
        clean = _validate_database_name(database, configured=False)
        allowlist = self.database_allowlist()
        if clean in allowlist:
            return clean
        folded_matches = [name for name in allowlist if name.casefold() == clean.casefold()]
        if len(folded_matches) > 1:
            raise ConfigurationError("Database selection is case-ambiguous; use an exact configured identity")
        if folded_matches:
            raise ConfigurationError("Database selection must use the exact configured identity")
        raise ConfigurationError("Database selection is not in the configured allowlist")

    def selected_databases(self, *, required: bool = False) -> tuple[str, ...]:
        """Validate selected targets as an exact, duplicate-free allowlist subset."""
        allowlist = self.database_allowlist()
        selected = _validate_database_tuple(self.databases, configured=True)
        if required and not selected:
            raise ConfigurationError("A configured database selection is required for a live operation")
        for database in selected:
            if database.casefold() == "msdb":
                raise ConfigurationError("msdb is reserved for the separately authorized SQL Agent capability")
            if database not in allowlist:
                raise ConfigurationError("Database selection is not in the configured allowlist")
        return selected

    def require_selected_database(self, database: object) -> str:
        canonical = self.require_configured_database(database)
        if canonical not in self.selected_databases(required=True):
            raise ConfigurationError("Database is configured but is outside the selected operation scope")
        return canonical

    def with_mode_override(self, mode: str | None) -> "Settings":
        if mode is None:
            return self
        normalized = mode.strip().lower()
        if normalized not in VALID_MODES:
            raise ConfigurationError(f"--mode must be one of: {', '.join(sorted(VALID_MODES))}")
        return replace(self, discovery_mode=normalized)

    def transport_configuration(self) -> tuple[str, str]:
        """Return the approved driver and checked TCP endpoint without resolving it."""
        if self.encrypt is not True:
            raise TransportConfigurationError("MSSQL_ENCRYPTION_REQUIRED", "Set MSSQL_ENCRYPT=yes.")
        if self.trust_server_certificate is not False:
            raise TransportConfigurationError(
                "MSSQL_CERTIFICATE_VALIDATION_REQUIRED", "Set MSSQL_TRUST_SERVER_CERTIFICATE=no.",
            )
        driver = _SQL_DRIVERS.get(self.driver.strip().casefold())
        if not driver:
            raise TransportConfigurationError(
                "MSSQL_DRIVER_UNSUPPORTED", "Select Microsoft ODBC Driver 17 or 18 for SQL Server.",
            )
        endpoint = _sql_tcp_endpoint(self.server) if self.server else ""
        return driver, endpoint

    def validate_for_connection(self) -> tuple[str, str]:
        transport = self.transport_configuration()
        if not transport[1]:
            raise TransportConfigurationError("MSSQL_ENDPOINT_REQUIRED", "Set MSSQL_SERVER for a live connection.")
        self.selected_databases(required=True)
        if self.trusted_connection:
            if self.username or self.password:
                raise ConfigurationError("Do not set SQL credentials when MSSQL_TRUSTED_CONNECTION=true")
        elif not self.username or not self.password:
            raise ConfigurationError("MSSQL_USERNAME and MSSQL_PASSWORD are required for SQL authentication")
        return transport

    def validate_for_web(self) -> None:
        if self.web_host.casefold() not in LOOPBACK_HOSTS:
            raise ConfigurationError("WEB_HOST must be a loopback host (127.0.0.1, localhost, or ::1)")
        if not 1 <= self.web_port <= 65535:
            raise ConfigurationError("WEB_PORT must be between 1 and 65535")
        if self.max_concurrent_discovery_jobs != 1:
            raise ConfigurationError("v3 permits exactly one concurrent discovery job per configured server")

    def sanitized(self) -> dict[str, object]:
        try:
            _driver, endpoint = self.transport_configuration()
            transport_status = "READY_FOR_TEST" if endpoint else "NOT_CONFIGURED"
        except TransportConfigurationError as exc:
            transport_status = exc.code
        return {
            "server": "[SANITIZED]" if self.server else "[NOT CONFIGURED]",
            "transport_status": transport_status,
            "databases": list(self.databases),
            "configured_databases": list(self.database_allowlist()),
            "driver": _SQL_DRIVERS.get(self.driver.strip().casefold(), "[UNSUPPORTED DRIVER]"),
            "trusted_connection": self.trusted_connection,
            "username": "[REDACTED]" if self.username else "[NOT SET]",
            "password": "[REDACTED]" if self.password else "[NOT SET]",
            "encrypt": self.encrypt,
            "trust_server_certificate": self.trust_server_certificate,
            "query_timeout_seconds": self.query_timeout_seconds,
            "discovery_mode": self.discovery_mode,
            "profile_include_sample_data": self.profile_include_sample_data,
            "profile_mask_sensitive_data": self.profile_mask_sensitive_data,
            "profile_sample_rows": self.profile_sample_rows,
            "profile_exact_row_counts": self.profile_exact_row_counts,
            "profile_exact_row_count_threshold": self.profile_exact_row_count_threshold,
            "profile_distinct_values": self.profile_distinct_values,
            "profile_max_distinct_values": self.profile_max_distinct_values,
            "profile_large_table_threshold": self.profile_large_table_threshold,
            "sample_tables": self.sample_tables,
            "sample_views": self.sample_views,
            "sample_large_tables": self.sample_large_tables,
            "sample_row_limit": self.sample_row_limit,
            "full_readonly_sample_row_limit": self.full_readonly_sample_row_limit,
            "full_readonly_profile_threshold": self.full_readonly_profile_threshold,
            "full_readonly_exact_count_threshold": self.full_readonly_exact_count_threshold,
            "full_readonly_relationship_threshold": self.full_readonly_relationship_threshold,
            "full_readonly_low_cardinality_limit": self.full_readonly_low_cardinality_limit,
            "full_readonly_extended_validation": self.full_readonly_extended_validation,
            "discover_sql_agent_jobs": self.discover_sql_agent_jobs,
            "sql_agent_requested": self.sql_agent_requested,
            "discover_security_metadata": self.discover_security_metadata,
            "output_root": str(self.output_root),
            "git_export_root": str(self.git_export_root),
            "sanitize_server_name": True,
            "web_host": self.web_host,
            "web_port": self.web_port,
            "web_auto_open_browser": self.web_auto_open_browser,
            "max_concurrent_discovery_jobs": self.max_concurrent_discovery_jobs,
            "enable_three_run_comparison": self.enable_three_run_comparison,
            "sensitivity_overrides_file": str(self.sensitivity_overrides_file),
            "git_export_sample_policy": self.git_export_sample_policy,
            "git_export_profile_value_policy": self.git_export_profile_value_policy,
        }
