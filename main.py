"""Canonical launcher for the local Web UI and read-only CLI."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parent
SOURCE_ROOT = PROJECT_ROOT / "src"
if str(SOURCE_ROOT) not in sys.path:
    sys.path.insert(0, str(SOURCE_ROOT))

from mssql_database_documenter import __version__


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read-only MSSQL documentation dashboard")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--env-file", type=Path, default=Path(".env"))
    commands = parser.add_subparsers(dest="command")
    web = commands.add_parser("web", help="Launch the localhost-only dashboard")
    web.add_argument("--no-browser", action="store_true", help="Do not open the system browser")
    commands.add_parser("self-test", help="Run the offline developer test suite; never connects or creates evidence")
    commands.add_parser("test-connection", help="Run the safe console connection check")
    cli = commands.add_parser("cli", help="Run a predefined discovery mode from the console")
    cli.add_argument("--mode", required=True, choices=("metadata", "metadata+logic", "safe-profile", "full-readonly"))
    cli.add_argument("--database", help="Use one explicitly configured database")
    cli.add_argument("--action", choices=("all", "discover-and-report"), default="all")
    regenerate = commands.add_parser(
        "regenerate-reports",
        help="Regenerate reports offline from one existing manifested output run",
    )
    regenerate.add_argument("--run", required=True, help="Manifested output run path or output: reference")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    command = args.command or "web"
    if command == "self-test":
        from mssql_database_documenter.selftest import run_self_test

        result = run_self_test(project_root=PROJECT_ROOT)
        print(json.dumps(result, indent=2))
        return 0 if result["status"] == "PASS" else 1
    if command == "web":
        from mssql_database_documenter.web.app import run_web

        return run_web(args.env_file, auto_open=not getattr(args, "no_browser", False))
    from mssql_database_documenter.cli import main as cli_main
    if command == "test-connection":
        return cli_main(["--env-file", str(args.env_file), "test-connection"])
    if command == "regenerate-reports":
        return cli_main([
            "--env-file", str(args.env_file), "regenerate-reports", "--run", args.run,
        ])
    forwarded = ["--env-file", str(args.env_file), "--mode", args.mode]
    if args.database is not None:
        forwarded.extend(("--database", args.database))
    forwarded.append(args.action)
    return cli_main(forwarded)


if __name__ == "__main__":
    raise SystemExit(main())
