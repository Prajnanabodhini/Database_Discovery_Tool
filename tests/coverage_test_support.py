"""Offline synthetic source observations through the registered producer cursor."""

import hashlib
import json
from unittest.mock import Mock

from mssql_database_documenter.artifact_access import ArtifactTree
from mssql_database_documenter.config import Settings
from mssql_database_documenter.fullrun import SequentialRun
from mssql_database_documenter.programmable_queries import PROGRAMMABLE_QUERIES
from mssql_database_documenter.queries import METADATA_QUERIES, QUERIES
from mssql_database_documenter.run_admission import checksum_records, inventory_names
from mssql_database_documenter.safety import ReadOnlyCursor


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def reseal(root):
    tree = ArtifactTree(root)
    name = "00_Run_Metadata/checksums.sha256"
    path = root / "00_Run_Metadata/manifest.json"
    manifest = json.loads(path.read_bytes())
    manifest["files"] = sorted(set(inventory_names(tree)) | {name})
    path.write_text(json.dumps(manifest), encoding="utf-8")
    (root / name).write_text(
        "\n".join(checksum_records(tree, manifest["files"], exclude=name)) + "\n", encoding="utf-8",
    )


def produced_run(
    output, day, database="SyntheticSchool", *, instance="synthetic-instance", reader="synthetic-reader",
    permission=(1, 1, 1), views=(), procedures=(), fail_query="", end_day=None, metrics=None,
):
    run = SequentialRun(Settings(
        server="synthetic-server", databases=(database,), output_root=output, discovery_mode="metadata+logic",
    ), database)
    by_sql = {query.sql: query for query in QUERIES + METADATA_QUERIES + PROGRAMMABLE_QUERIES}
    driver = Mock()
    identity = {
        "database_name": database, "server_name": "synthetic-capture-server",
        "login_name": "synthetic-capture-principal",
        "database_source_identity_sha256": digest(f"{instance}|{database}"),
        "server_instance_identity_sha256": digest(instance),
        "principal_identity_sha256": digest(reader),
        "has_view_definition": permission[0], "has_database_select": permission[1],
        "is_database_owner_context": permission[2],
    }
    fixtures = {
        "connection_identity": [identity],
        "server_capabilities": [{"product_version": "16.0", "engine_edition": 3}],
        "database_capabilities": [{"database_name": database, "collation_name": "Latin1_General_100_CI_AS"}],
        "schemas": [{"database_name": database, "schema_name": "dbo", "schema_id": 1}],
        "tables": [{"database_name": database, "schema_name": "dbo", "object_name": "ObservedTable",
                    "object_id": 100, "read_proof_column_count": 1}],
        "columns": [{"database_name": database, "schema_name": "dbo", "object_name": "ObservedTable",
                     "column_name": "ObservedColumn", "data_type": "int", "system_data_type": "int",
                     "object_id": 100, "column_id": 1, "object_type": "USER_TABLE", "is_computed": 0}],
    }
    for name, entries in (("views", views), ("procedures", procedures)):
        fixtures[name] = [
            {"database_name": database, "schema_name": "dbo", "object_name": item, "object_id": 200 + index,
             "definition": text}
            for index, (item, text) in enumerate(entries)
        ]

    def execute(sql):
        query = by_sql[sql]
        if query.name == fail_query:
            raise PermissionError("Synthetic SELECT permission was denied")
        rows = fixtures.get(query.name, [])
        keys = tuple(dict.fromkeys([
            *query.columns, *(key for row in rows for key in row),
        ]))
        if not keys and query in PROGRAMMABLE_QUERIES:
            keys = run._programmable_headers(query.name)
        driver.description = [(key,) for key in keys]
        driver.fetchall.return_value = [tuple(row.get(key) for key in keys) for row in rows]

    driver.execute.side_effect = execute
    run.cursor = ReadOnlyCursor(driver)
    run.stage("03", "connection", run.prompt03_connection)
    run.stage("04", "metadata", run.prompt04_metadata)
    run.stage("05", "programmable_objects", run.prompt05_programmable)
    actual = {row["prompt"]: row for row in run.status}
    run.status = [
        actual.get(step["prompt"], {
            "prompt": step["prompt"], "stage": step["stage"], "status": step["expected_status"],
        })
        for step in run.expected_stage_plan
    ]
    run.started_utc = f"2026-01-{day:02d}T01:00:00+00:00"
    run.finished_utc = f"2026-01-{end_day or day:02d}T02:00:00+00:00"
    run.stop_reason = "FULL_EXPECTED_STAGE_PLAN_ACCOUNTED"
    run.operation_phase = "SUCCESS"
    if metrics is not None:
        run.artifact("DATABASE_SUMMARY_METRICS.json").write_text(json.dumps(metrics), encoding="utf-8")
    run.finalize()
    return run.root

