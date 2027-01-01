"""Opt-in pytest recorder for the v3.1.4 offline evidence gate."""

from pathlib import Path
import json

import pytest


def pytest_addoption(parser):
    parser.addoption("--v314-evidence", metavar="FILE", help="Write exact offline test outcomes as JSON")


def pytest_configure(config):
    destination = config.getoption("--v314-evidence")
    if destination:
        if config.option.markexpr.strip() != "not live":
            raise pytest.UsageError("The traceability recorder requires -m 'not live'")
        config.pluginmanager.register(_Recorder(Path(destination)), "v314-offline-evidence")


class _Recorder:
    def __init__(self, destination):
        self.destination = destination
        self.items = {}
        self.deselected = 0

    def pytest_deselected(self, items):
        self.deselected += len(items)

    def pytest_collection_finish(self, session):
        for item in session.items:
            if item.get_closest_marker("live"):
                raise pytest.UsageError("A live test was selected for offline evidence")
            if item.nodeid in self.items:
                raise pytest.UsageError("Duplicate offline test node")
            self.items[item.nodeid] = {
                "file": item.path.relative_to(session.config.rootpath).as_posix(),
                "line": item.location[1] + 1,
                "phases": {},
                "xfail": False,
            }

    def pytest_runtest_logreport(self, report):
        # Subtest results remain in the pytest summary. Only base test phases
        # identify whether the selected node itself ran, skipped, or failed.
        if type(report) is not pytest.TestReport:
            return
        row = self.items[report.nodeid]
        row["phases"][report.when] = report.outcome
        if hasattr(report, "wasxfail"):
            row["xfail"] = True
        if report.skipped:
            reason = report.longrepr[-1] if isinstance(report.longrepr, tuple) else str(report.longrepr)
            row["skip_reason"] = reason

    def pytest_sessionfinish(self, session, exitstatus):
        with self.destination.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump({
                "marker_expression": session.config.option.markexpr,
                "exit": int(exitstatus),
                "deselected": self.deselected,
                "nodes": self.items,
            }, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
