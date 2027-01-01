"""Synthetic metadata and actual stage-to-cursor proof checks for R-01."""

import csv
import json
from unittest.mock import Mock

import pytest

from mssql_database_documenter.config import Settings
from mssql_database_documenter.fullrun import SequentialRun
from mssql_database_documenter.profiling.read_safety import (
    DataReadProofContext, READ_CATALOGUE_FIELDS, evaluate_run_data_read_safety,
)
from mssql_database_documenter.programmable_queries import PROGRAMMABLE_QUERIES
from mssql_database_documenter.queries import METADATA_QUERIES, QUERIES
from mssql_database_documenter.safety import ReadOnlyCursor, UnsafeSqlError


DATABASE = "FixtureDb"


def _object(name, identity, count, schema="dbo"):
    return {
        "database_name": DATABASE, "schema_name": schema, "object_name": name,
        "object_id": identity, "read_proof_column_count": count,
    }


def _column(obj, name, minor, kind="USER_TABLE", *, computing=False):
    return {
        **obj, "column_name": name, "column_id": minor, "is_computed": computing,
        "is_hidden": False, "is_assembly_type": False, "object_type": kind, "data_type": "int",
        "computed_definition": "(dbo.LocalValue())" if computing else None,
    }


def _dependency(source, target, source_minor=0, target_minor=0, target_column=None):
    return {
        "source_database": DATABASE, "source_schema": source["schema_name"],
        "source_object": source["object_name"], "source_object_id": source["object_id"],
        "source_type": source.get("object_type"),
        "source_column_id": source_minor, "target_database": DATABASE,
        "target_server": None, "target_schema": target["schema_name"], "target_object": target["object_name"],
        "referenced_id": target["object_id"], "target_column_id": target_minor, "target_column": target_column,
        "is_ambiguous": False, "is_caller_dependent": False, "read_proof_target_class": "OBJECT_OR_COLUMN",
    }


def _catalogues(*, indirect=False):
    main = _object("BaseFixture", 10, 2)
    lookup = _object("LookupFixture", 20, 1)
    function = {**_object("LocalValue", 30, 0), "type_desc": "SQL_SCALAR_FUNCTION", "definition": "RETURN 7"}
    columns = [_column(main, "LookupId", 1), _column(main, "DerivedValue", 2, computing=True), _column(lookup, "LookupId", 1)]
    rows = {
        "connection_identity": [{"database_name": DATABASE, "has_view_definition": 1}],
        "tables": [main, lookup], "columns": columns, "functions": [function],
        "table_sizes": [{**main, "row_count": 1}, {**lookup, "row_count": 1}],
        "dependencies": [_dependency(main, function, source_minor=2)],
        "foreign_keys": [{
            "source_schema": "dbo", "source_object": "BaseFixture", "source_column": "LookupId",
            "target_schema": "dbo", "target_object": "LookupFixture", "target_column": "LookupId",
            "constraint_name": "FK_Fixture_Lookup", "constraint_column_id": 1,
        }],
        "primary_keys": [{**main, "column_name": "LookupId", "constraint_name": "PK_Fixture", "key_ordinal": 1}],
    }
    if indirect:
        synonym = {**_object("AliasFixture", 40, 0), "base_object_name": "[FixtureDb].[dbo].[BaseFixture]"}
        view = {**_object("ReportFixture", 50, 1, "reporting"), "definition": "SELECT DerivedValue FROM dbo.AliasFixture"}
        rows["synonyms"] = [synonym]
        rows["views"] = [view]
        rows["columns"].append(_column(view, "DerivedValue", 1, "VIEW"))
        rows["dependencies"].append(_dependency(view, synonym))
    return rows


def _run(tmp_path, catalogues, *, mode="safe-profile", broken_header="", fail_query="", sample_tables=True):
    run = SequentialRun(Settings(
        server="synthetic-sql", databases=(DATABASE,), output_root=tmp_path / "output",
        discovery_mode=mode, sample_tables=sample_tables, sample_views=True, sample_row_limit=3,
        full_readonly_sample_row_limit=3,
        profile_exact_row_counts=True,
    ), DATABASE)
    by_sql = {query.sql: query for query in QUERIES + METADATA_QUERIES + PROGRAMMABLE_QUERIES}
    driver = Mock()
    dynamic_sql = []

    def execute(sql):
        if sql in by_sql:
            query = by_sql[sql]
            name = query.name
            if name == fail_query:
                raise RuntimeError("Synthetic catalogue permission was denied")
            rows = catalogues.get(name, [])
            keys = tuple(dict.fromkeys((*query.columns, *READ_CATALOGUE_FIELDS.get(name, ()), *(key for row in rows for key in row))))
            if name == broken_header:
                missing = "is_computed" if name == "columns" else "is_enabled"
                keys = tuple(key for key in keys if key != missing)
        else:
            dynamic_sql.append(sql)
            if sql.startswith("SELECT COUNT_BIG(*) AS exact_rows"):
                rows = [{"exact_rows": 1}]
            elif sql.startswith("SELECT COUNT_BIG(*) AS total_rows"):
                rows = [{"total_rows": 1, "non_null_count": 1, "distinct_count": 1, "minimum_value": 7, "maximum_value": 7}]
            elif "GROUP BY" in sql:
                rows = [{"value": 7, "value_count": 1}]
            elif sql.startswith("SELECT COUNT_BIG(*) AS source_rows"):
                rows = [{"source_rows": 1, "null_source_values": 0, "source_distinct_values": 1, "orphan_rows": 0}]
            elif sql.startswith("SELECT TOP (3)"):
                rows = [{"DerivedValue": 7}] if "[reporting]" in sql else [{"LookupId": 7}]
            else:
                pytest.fail("Unexpected synthetic SQL surface")
            keys = tuple(rows[0])
        driver.description = [(key,) for key in keys]
        driver.fetchall.return_value = [tuple(row.get(key) for key in keys) for row in rows]

    driver.execute.side_effect = execute
    run.cursor = ReadOnlyCursor(driver)
    run.prompt03_connection()
    run.prompt04_metadata()
    run.prompt05_programmable()
    assert not dynamic_sql
    driver.execute.reset_mock()
    return run, driver, dynamic_sql


def _view_result(run):
    return next(row for row in run.data["sample_index"] if row["object_type"] == "VIEW")


def test_complete_indirect_chain_keeps_bounded_local_sample(tmp_path):
    run, driver, sent = _run(tmp_path, _catalogues(indirect=True), sample_tables=False)
    run.prompt08_samples()
    assert sent == ["SELECT TOP (3) [DerivedValue] FROM [reporting].[ReportFixture]"]
    driver.execute.assert_called_once_with(sent[0])
    assert _view_result(run)["status"] == "SAMPLED"
    assert _view_result(run)["returned_rows"] == 1


@pytest.mark.parametrize(("missing", "reason"), [
    ("columns", "OBJECT_COLUMN_CATALOGUE_INCOMPLETE_OR_INCONSISTENT"),
    ("attribution", "TABLE_EXPRESSION_COLUMN_ATTRIBUTION_INCOMPLETE"),
    ("computed_dependency", "COMPUTED_COLUMN_DEPENDENCY_UNPROVEN"),
    ("computed_flag", "COLUMN_COMPUTED_OR_HIDDEN_STATUS_UNPROVEN"),
    ("computed_definition", "COMPUTED_COLUMN_DEFINITION_UNAVAILABLE"),
    ("wrong_minor", "PROJECTED_COLUMN_MISSING_OR_AMBIGUOUS"),
    ("target_type", "DEPENDENCY_TARGET_CLASS_UNPROVEN"),
])
def test_indirect_unproved_metadata_stops_before_the_cursor(tmp_path, missing, reason):
    data = _catalogues(indirect=True)
    if missing == "columns":
        del data["columns"][1]
    elif missing == "attribution":
        data["dependencies"][0]["source_column_id"] = None
    elif missing == "computed_dependency":
        del data["dependencies"][0]
    elif missing == "computed_flag":
        data["columns"][1]["is_computed"] = None
    elif missing == "computed_definition":
        data["columns"][1]["computed_definition"] = None
    elif missing == "wrong_minor":
        data["dependencies"][1].update(referenced_id=10, target_schema="dbo", target_object="BaseFixture", target_column_id=99)
    else:
        data["dependencies"][0]["read_proof_target_class"] = "TYPE"
    run, driver, sent = _run(tmp_path, data, sample_tables=False)
    run.prompt08_samples()
    assert not sent
    driver.execute.assert_not_called()
    assert reason in _view_result(run)["eligibility_reason"]
    assert _view_result(run)["returned_rows"] == ""
    with run.artifact("SAMPLE_INDEX.csv").open(encoding="utf-8-sig", newline="") as source:
        persisted = next(row for row in csv.DictReader(source) if row["object_type"] == "VIEW")
    assert persisted["returned_rows"] == "" and reason in persisted["eligibility_reason"]
    assert not run.data["sample_rows"].get("reporting.ReportFixture")


@pytest.mark.parametrize("unknown", ["permissions", "result_schema", "query_failure"])
def test_unobserved_empty_catalogue_never_establishes_permission(tmp_path, unknown):
    data = _catalogues()
    if unknown == "permissions":
        data["connection_identity"][0]["has_view_definition"] = None
    run, driver, sent = _run(
        tmp_path, data, mode="full-readonly",
        broken_header="security_predicates" if unknown == "result_schema" else "",
        fail_query="dependencies" if unknown == "query_failure" else "",
    )
    run.prompt06_size_shape()
    run.prompt07_profile()
    run.prompt08_samples()
    run.prompt10_relationships()
    assert not sent
    driver.execute.assert_not_called()
    assert all(row["row_count_type"] == "ESTIMATED" for row in run.data["table_shape"])
    assert run.data["column_profile"][0]["total_rows"] == ""
    assert run.data["orphan_analysis"][0]["orphan_rows"] == ""
    assert "INCOMPLETE_SAFETY_CATALOGUE" in run.data["sample_index"][0]["eligibility_reason"]
    run._write_control_files(final=False)
    run._snapshot_integrity()
    coverage = json.loads(run.artifact("run_summary.json").read_text(encoding="utf-8"))
    assert coverage["data_read_safety"]["state"] == "PARTIAL"


def test_physical_data_reads_keep_mode_bounds_and_exact_identities(tmp_path):
    data = _catalogues()
    # A physical-only projection and count need no proof of an excluded expression.
    del data["dependencies"][0]
    run, driver, sent = _run(tmp_path, data, mode="full-readonly")
    run.prompt06_size_shape()
    run.prompt07_profile()
    run.prompt08_samples()
    run.prompt10_relationships()
    assert driver.execute.call_count == len(sent) == 10
    assert sum(stmt.startswith("SELECT COUNT_BIG(*) AS exact_rows") for stmt in sent) == 2
    assert sum(stmt.startswith("SELECT COUNT_BIG(*) AS total_rows") for stmt in sent) == 2
    assert sum("GROUP BY [LookupId]" in stmt for stmt in sent) == 2
    assert sum(stmt.startswith("SELECT TOP (3) [LookupId]") for stmt in sent) == 2
    assert sum("LEFT JOIN [dbo].[LookupFixture] AS t" in stmt for stmt in sent) == 1
    assert sum("LEFT JOIN [dbo].[BaseFixture] AS t" in stmt for stmt in sent) == 1
    assert all("[DerivedValue]" not in stmt for stmt in sent)
    assert all(row["row_count_type"] == "EXACT" for row in run.data["table_shape"])
    assert run.data["orphan_analysis"][0]["analysis_status"] == "DATA_VALIDATED"


def test_exact_count_is_distinct_from_unknown_or_mismatched_projection(tmp_path):
    run, driver, _ = _run(tmp_path, _catalogues(), mode="full-readonly")
    def decide(context, root_id=10):
        return evaluate_run_data_read_safety(
            run, schema_name="dbo", object_name="BaseFixture", object_id=root_id,
            object_type="USER_TABLE", proof_context=context,
        )
    assert decide(DataReadProofContext("EXACT_ROW_COUNT", count_only=True)).allowed
    assert not decide(DataReadProofContext("BOUNDED_SAMPLE")).allowed
    assert not decide(DataReadProofContext("BOUNDED_SAMPLE", count_only=True)).allowed
    assert not decide(DataReadProofContext("COLUMN_PROFILE", projected_columns=("LookupId",), column_ids=(2,))).allowed
    assert not decide(DataReadProofContext("EXACT_ROW_COUNT", count_only=True), root_id=20).allowed
    driver.execute.assert_not_called()


def test_final_boundary_requires_the_current_run_proof_and_exact_sample(tmp_path):
    run, driver, _ = _run(tmp_path, _catalogues())
    decision = evaluate_run_data_read_safety(
        run, schema_name="dbo", object_name="BaseFixture", object_id=10, object_type="USER_TABLE",
        proof_context=DataReadProofContext("BOUNDED_SAMPLE", projected_columns=("LookupId",), column_ids=(1,)),
    )
    assert decision.allowed
    def execute(sql, decisions):
        return run.fetch_dynamic(sql, prompt="08", stage="samples", schema="dbo",
                                 obj="BaseFixture", query_name="bounded_sample", read_proofs=decisions)
    safe = "SELECT TOP (3) [LookupId] FROM [dbo].[BaseFixture]"
    with pytest.raises(UnsafeSqlError, match="DATA_READ_PROOF"):
        execute(safe, ())
    with pytest.raises(UnsafeSqlError, match="DATA_READ_SQL_DOES_NOT_MATCH_PROOF"):
        execute("SELECT TOP (3) [DerivedValue] FROM [dbo].[BaseFixture]", (decision,))
    with pytest.raises(UnsafeSqlError, match="DATA_READ_SQL_DOES_NOT_MATCH_PROOF"):
        execute("SELECT TOP (3) [LookupId] FROM [dbo].[LookupFixture]", (decision,))
    with pytest.raises(UnsafeSqlError, match="DATA_READ_SQL_DOES_NOT_MATCH_PROOF"):
        execute("SELECT TOP (4) [LookupId] FROM [dbo].[BaseFixture]", (decision,))
    driver.execute.assert_not_called()
    assert execute(safe, (decision,)) == [{"LookupId": 7}]

    other, other_driver, _ = _run(tmp_path / "other", _catalogues())
    with pytest.raises(UnsafeSqlError, match="DATA_READ_PROOF"):
        other.fetch_dynamic(safe, prompt="08", stage="samples", schema="dbo", obj="BaseFixture",
                            query_name="bounded_sample", read_proofs=(decision,))
    other_driver.execute.assert_not_called()


def test_missing_column_proof_does_not_turn_a_physical_count_into_a_projection(tmp_path):
    run, _, sent = _run(tmp_path, _catalogues(), mode="full-readonly", broken_header="columns")
    run.prompt06_size_shape()
    run.prompt07_profile()
    assert len(sent) == 2
    assert all(statement.startswith("SELECT COUNT_BIG(*) AS exact_rows") for statement in sent)
    assert all(row["row_count_type"] == "EXACT" for row in run.data["table_shape"])
    assert run.data["column_profile"][0]["total_rows"] == ""
    assert "INCOMPLETE_SAFETY_CATALOGUE_COLUMNS" in run.data["column_profile"][0]["read_safety_reason"]


def test_deep_local_synonym_graph_stops_before_data_read(tmp_path):
    data = _catalogues(indirect=True)
    aliases = data["synonyms"]
    for index in range(65):
        schema, name = "dbo", f"AliasLevel{index}"
        previous = aliases[-1]
        previous["base_object_name"] = f"[{schema}].[{name}]"
        aliases.append({**_object(name, 100 + index, 0, schema), "base_object_name": "[dbo].[BaseFixture]"})
    run, driver, sent = _run(tmp_path, data, sample_tables=False)
    run.prompt08_samples()
    assert "DEPENDENCY_TRAVERSAL_BUDGET_EXCEEDED" in _view_result(run)["eligibility_reason"]
    assert not sent
    driver.execute.assert_not_called()


def test_rls_metadata_stops_all_actual_data_stage_calls(tmp_path):
    data = _catalogues()
    data["security_predicates"] = [
        {"database_name": DATABASE, "target_object_id": row["object_id"], "is_enabled": True,
         "target_schema": row["schema_name"], "target_object": row["object_name"]}
        for row in data["tables"]
    ]
    run, driver, sent = _run(tmp_path, data, mode="full-readonly")
    run.prompt06_size_shape()
    run.prompt07_profile()
    run.prompt08_samples()
    run.prompt10_relationships()
    driver.execute.assert_not_called()
    assert not sent
    assert "ROW_LEVEL_SECURITY_PREDICATE" in run.data["table_shape"][0]["read_safety_reason"]
    assert "ROW_LEVEL_SECURITY_PREDICATE" in run.data["column_profile"][0]["read_safety_reason"]
    assert "ROW_LEVEL_SECURITY_PREDICATE" in run.data["sample_index"][0]["eligibility_reason"]
    assert "ROW_LEVEL_SECURITY_PREDICATE" in run.data["orphan_analysis"][0]["analysis_status"]
