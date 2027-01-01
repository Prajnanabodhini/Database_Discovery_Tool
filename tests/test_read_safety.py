import unittest
from pathlib import Path
import tempfile
from unittest.mock import MagicMock

from read_safety_test_support import column_count_fixture, observe_fixture_catalogues

from mssql_database_documenter.config import Settings
from mssql_database_documenter.fullrun import SequentialRun
from mssql_database_documenter.profiling.read_safety import (
    DataReadProofContext,
    evaluate_data_read_safety,
    evaluate_run_data_read_safety,
)
from mssql_database_documenter.profiling.sampler import build_sample_plan


COMPLETE = {
    "objects": True,
    "columns": True,
    "dependencies": True,
    "synonyms": True,
    "external_tables": True,
    "security_predicates": True,
}


class RecursiveReadSafetyTests(unittest.TestCase):
    @staticmethod
    def decide(**updates):
        values = {
            "current_database": "School",
            "schema_name": "reporting",
            "object_name": "OuterView",
            "object_id": 1,
            "object_type": "VIEW",
            "tables": ({"schema_name": "dbo", "object_name": "Student", "object_id": 3, "object_type": "USER_TABLE"},),
            "views": (
                {"schema_name": "reporting", "object_name": "OuterView", "object_id": 1, "object_type": "VIEW", "definition_available": True, "definition_sanitized": "SELECT * FROM reporting.InnerView"},
                {"schema_name": "reporting", "object_name": "InnerView", "object_id": 2, "object_type": "VIEW", "definition_available": True, "definition_sanitized": "SELECT * FROM dbo.Student"},
            ),
            "dependencies": (
                {"source_object_id": 1, "referenced_id": 2, "target_schema": "reporting", "target_object": "InnerView"},
                {"source_object_id": 2, "referenced_id": 3, "target_schema": "dbo", "target_object": "Student"},
            ),
            "static_references": (),
            "synonyms": (),
            "external_tables": (),
            "security_predicates": (),
            "catalog_completeness": COMPLETE,
        }
        values.update(updates)
        for row in values["tables"]:
            row.setdefault("object_type", "USER_TABLE")
        columns = list(values.get("columns", ()))
        for row in (*values["tables"], *values["views"]):
            if not any(col["object_id"] == row["object_id"] for col in columns):
                columns.append({
                    "object_id": row["object_id"], "schema_name": row["schema_name"],
                    "object_name": row["object_name"], "column_id": 1, "column_name": "Value",
                    "is_computed": False, "is_hidden": False,
                })
        for name in ("tables", "views"):
            values[name] = column_count_fixture(values[name], columns)
        values["columns"] = columns
        values.setdefault("proof_context", DataReadProofContext("BOUNDED_SAMPLE", projected_columns=("Value",)))
        return evaluate_data_read_safety(**values)

    def test_local_transitive_chain_is_allowed(self):
        decision = self.decide()
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.status, "ELIGIBLE_LOCAL_ONLY_DATA_READ")

    def test_transitive_other_database_is_denied_with_path(self):
        decision = self.decide(dependencies=(
            {"source_object_id": 1, "referenced_id": 2, "target_schema": "reporting", "target_object": "InnerView"},
            {"source_object_id": 2, "target_database": "OtherDb", "target_schema": "dbo", "target_object": "Student"},
        ))
        self.assertFalse(decision.allowed)
        self.assertIn("CROSS_DATABASE_DEPENDENCY", decision.reasons)
        self.assertEqual(decision.dependency_path[:2], ("reporting.OuterView", "reporting.InnerView"))
        self.assertNotIn("OtherDb", decision.reason_text)

    def test_linked_server_and_pass_through_are_denied_without_server_identity(self):
        linked = self.decide(dependencies=({"source_object_id": 1, "target_server": "SecretServer", "target_database": "School", "target_schema": "dbo", "target_object": "Student"},))
        self.assertIn("LINKED_SERVER_DEPENDENCY", linked.reasons)
        self.assertNotIn("SecretServer", linked.reason_text)
        primitive = self.decide(views=({"schema_name": "reporting", "object_name": "OuterView", "object_id": 1, "object_type": "VIEW", "definition_available": True, "definition_sanitized": "SELECT * FROM OPENQUERY(Remote, 'SELECT 1')"},), dependencies=())
        self.assertIn("EXTERNAL_QUERY_PRIMITIVE_OPENQUERY", primitive.reasons)

    def test_synonym_chain_is_resolved_and_external_synonym_is_denied(self):
        views = ({"schema_name": "reporting", "object_name": "OuterView", "object_id": 1, "object_type": "VIEW", "definition_available": True, "definition_sanitized": "SELECT * FROM dbo.StudentAlias"},)
        synonym = {"schema_name": "dbo", "object_name": "StudentAlias", "object_id": 4, "object_type": "SYNONYM", "base_object_name": "[School].[dbo].[Student]"}
        local = self.decide(views=views, synonyms=(synonym,), dependencies=({"source_object_id": 1, "referenced_id": 4, "target_schema": "dbo", "target_object": "StudentAlias"},))
        self.assertTrue(local.allowed)
        external = self.decide(views=views, synonyms=({**synonym, "base_object_name": "[OtherDb].[dbo].[Student]"},), dependencies=({"source_object_id": 1, "referenced_id": 4, "target_schema": "dbo", "target_object": "StudentAlias"},))
        self.assertIn("CROSS_DATABASE_SYNONYM", external.reasons)

    def test_nested_tsql_udf_chain_is_traversed_to_its_remote_leaf(self):
        functions = ({
            "schema_name": "dbo", "object_name": "StudentLabel", "object_id": 5,
            "object_type": "SQL_SCALAR_FUNCTION", "definition_available": True,
            "definition_sanitized": "RETURN (SELECT Name FROM dbo.Student)",
        },)
        local_dependencies = (
            {
                "source_object_id": 1, "referenced_id": 5,
                "target_schema": "dbo", "target_object": "StudentLabel",
            },
            {
                "source_object_id": 5, "referenced_id": 3,
                "target_schema": "dbo", "target_object": "Student",
            },
        )
        local = self.decide(functions=functions, dependencies=local_dependencies)
        self.assertTrue(local.allowed)

        remote_dependencies = (
            local_dependencies[0],
            {
                "source_object_id": 5, "target_database": "OtherDb",
                "target_schema": "dbo", "target_object": "Student",
            },
        )
        remote = self.decide(functions=functions, dependencies=remote_dependencies)
        self.assertFalse(remote.allowed)
        self.assertIn("CROSS_DATABASE_DEPENDENCY", remote.reasons)
        self.assertEqual(
            remote.dependency_path[:2],
            ("reporting.OuterView", "dbo.StudentLabel"),
        )
        self.assertNotIn("OtherDb", remote.reason_text)

    def test_opaque_ambiguous_caller_dependent_and_missing_targets_fail_closed(self):
        opaque = self.decide(views=({"schema_name": "reporting", "object_name": "OuterView", "object_id": 1, "object_type": "VIEW", "definition_available": False},), dependencies=())
        self.assertIn("MODULE_DEFINITION_UNAVAILABLE_OR_ENCRYPTED", opaque.reasons)
        for field in ("is_ambiguous", "is_caller_dependent"):
            with self.subTest(field=field):
                decision = self.decide(dependencies=({"source_object_id": 1, field: True, "target_schema": "dbo", "target_object": "Student"},))
                self.assertIn("AMBIGUOUS_CALLER_DEPENDENT_OR_OPAQUE_DEPENDENCY", decision.reasons)
        missing = self.decide(dependencies=({"source_object_id": 1, "referenced_id": 999, "target_schema": "dbo", "target_object": "Missing"},))
        self.assertIn("TARGET_OBJECT_MISSING_OR_AMBIGUOUS", missing.reasons)

    def test_cycles_and_traversal_budget_fail_closed(self):
        cycle = self.decide(dependencies=(
            {"source_object_id": 1, "referenced_id": 2, "target_schema": "reporting", "target_object": "InnerView"},
            {"source_object_id": 2, "referenced_id": 1, "target_schema": "reporting", "target_object": "OuterView"},
        ))
        self.assertIn("DEPENDENCY_CYCLE", cycle.reasons)
        budget = self.decide(max_nodes=1)
        self.assertIn("DEPENDENCY_TRAVERSAL_BUDGET_EXCEEDED", budget.reasons)

    def test_same_database_multipart_and_case_distinct_names_are_safe_only_when_exact(self):
        same_db = self.decide(dependencies=(
            {"source_object_id": 1, "referenced_id": 2, "target_schema": "reporting", "target_object": "InnerView"},
            {"source_object_id": 2, "target_database": "School", "target_schema": "dbo", "target_object": "student"},
        ), tables=(
            {"schema_name": "dbo", "object_name": "Student", "object_id": 3},
            {"schema_name": "dbo", "object_name": "student", "object_id": 4},
        ))
        self.assertTrue(same_db.allowed)
        ambiguous_case = self.decide(dependencies=(
            {"source_object_id": 1, "referenced_id": 2, "target_schema": "reporting", "target_object": "InnerView"},
            {"source_object_id": 2, "target_database": "School", "target_schema": "dbo", "target_object": "STUDENT"},
        ), tables=(
            {"schema_name": "dbo", "object_name": "Student", "object_id": 3},
            {"schema_name": "dbo", "object_name": "student", "object_id": 4},
        ))
        self.assertIn("TARGET_OBJECT_MISSING_OR_AMBIGUOUS", ambiguous_case.reasons)

    def test_external_table_rls_clr_and_incomplete_catalogues_are_denied(self):
        table_args = dict(schema_name="dbo", object_name="Student", object_id=3, object_type="USER_TABLE", views=(), dependencies=())
        external = self.decide(
            **{**table_args, "object_type": "EXTERNAL_TABLE"},
            tables=(),
            external_tables=({"schema_name": "dbo", "object_name": "Student", "object_id": 3, "object_type": "EXTERNAL_TABLE"},),
        )
        self.assertIn("EXTERNAL_TABLE_READ", external.reasons)
        rls = self.decide(**table_args, security_predicates=({"target_object_id": 3, "is_enabled": True},))
        self.assertIn("ROW_LEVEL_SECURITY_PREDICATE", rls.reasons)
        clr = self.decide(functions=({"schema_name": "dbo", "object_name": "UnsafeFn", "object_id": 5, "type": "FS"},), dependencies=({"source_object_id": 1, "referenced_id": 5, "target_schema": "dbo", "target_object": "UnsafeFn"},))
        self.assertIn("UNSAFE_CLR_FUNCTION", clr.reasons)
        incomplete = self.decide(catalog_completeness={**COMPLETE, "external_tables": False})
        self.assertIn("INCOMPLETE_SAFETY_CATALOGUE_EXTERNAL_TABLES", incomplete.reasons)

    def test_rls_policy_enablement_states_are_conservative(self):
        table_args = dict(
            schema_name="dbo", object_name="Student", object_id=3,
            object_type="USER_TABLE", views=(), dependencies=(),
        )
        for enabled in (True, 1, "1", "true", "yes", "on", "", None):
            with self.subTest(enabled=enabled):
                predicate = {"target_object_id": "3"}
                if enabled is not None:
                    predicate["is_enabled"] = enabled
                decision = self.decide(
                    **table_args, security_predicates=(predicate,),
                )
                self.assertFalse(decision.allowed)
                self.assertIn("ROW_LEVEL_SECURITY_PREDICATE", decision.reasons)

        for disabled in (False, 0, "0", "false", "no", "off"):
            with self.subTest(disabled=disabled):
                decision = self.decide(
                    **table_args,
                    security_predicates=({
                        "target_object_id": "3", "is_enabled": disabled,
                    },),
                )
                self.assertTrue(decision.allowed)
                self.assertEqual(
                    decision.status, "ELIGIBLE_LOCAL_ONLY_DATA_READ",
                )

    def test_security_predicate_catalogue_error_denies_run_read(self):
        run = MagicMock()
        run.database = "School"
        run.data = {
            "tables": [{
                "schema_name": "dbo", "object_name": "Student", "object_id": 3,
            }],
            "views": [], "functions": [], "synonyms": [],
            "dependencies": [], "static_references": [], "external_tables": [],
            "security_predicates": [],
        }
        run.errors = [{
            "query_name": "security_predicates",
            "sanitized_message": "catalogue unavailable",
        }]

        run.sensitive_values = ()
        observe_fixture_catalogues(run)
        decision = evaluate_run_data_read_safety(
            run, schema_name="dbo", object_name="Student",
            object_id=3, object_type="USER_TABLE",
            proof_context=DataReadProofContext("EXACT_ROW_COUNT", count_only=True),
        )

        self.assertFalse(decision.allowed)
        self.assertIn(
            "INCOMPLETE_SAFETY_CATALOGUE_SECURITY_PREDICATES",
            decision.reasons,
        )

    def test_safe_projection_never_uses_select_star(self):
        decision = self.decide(**{
            "schema_name": "dbo", "object_name": "Student", "object_id": 3,
            "object_type": "USER_TABLE", "views": (), "dependencies": (),
            "columns": (
                {"schema_name": "dbo", "object_name": "Student", "object_id": 3, "column_name": "StudentId", "column_id": 1, "is_computed": False, "is_hidden": False},
                {"schema_name": "dbo", "object_name": "Student", "object_id": 3, "column_name": "Name", "column_id": 2, "is_computed": False, "is_hidden": False},
            ),
            "proof_context": DataReadProofContext(
                "BOUNDED_SAMPLE", projected_columns=("StudentId", "Name"),
            ),
        })
        plan = build_sample_plan(
            schema_name="dbo", object_name="Student", object_type="USER_TABLE",
            requested_rows=5, sample_tables=True, sample_views=False,
            sample_large_tables=True, estimated_rows=1,
            profile_large_table_threshold=10, read_safety=decision,
            projection_columns=("StudentId", "Name"),
        )
        self.assertTrue(plan.enabled)
        self.assertNotIn("*", plan.sql)
        self.assertIn("[StudentId], [Name]", plan.sql)

    def test_unsafe_computed_expression_does_not_block_safe_table_projection(self):
        decision = self.decide(
            schema_name="dbo", object_name="Student", object_id=3,
            object_type="USER_TABLE", views=(),
            columns=(
                {"schema_name": "dbo", "object_name": "Student", "object_id": 3, "column_name": "StudentId", "column_id": 1, "is_computed": False, "is_hidden": False},
                {"schema_name": "dbo", "object_name": "Student", "object_id": 3, "column_name": "RemoteComputed", "column_id": 2, "computed_definition": "dbo.LocalFn()", "is_computed": True, "is_hidden": False},
            ),
            proof_context=DataReadProofContext(
                "COLUMN_PROFILE", projected_columns=("StudentId",),
            ),
            dependencies=({
                "source_object_id": 3, "source_column_id": 2,
                "target_database": "OtherDb", "target_schema": "dbo",
                "target_object": "RemoteFunction",
            },),
        )
        self.assertTrue(decision.allowed)

    def test_missing_root_is_never_fabricated_even_when_catalogues_are_complete(self):
        decision = self.decide(
            schema_name="dbo", object_name="MissingRoot", object_id=999,
            object_type="USER_TABLE", views=(), tables=(), dependencies=(),
            proof_context=DataReadProofContext("EXACT_ROW_COUNT", count_only=True),
        )
        self.assertFalse(decision.allowed)
        self.assertIn("ROOT_OBJECT_MISSING_OR_AMBIGUOUS", decision.reasons)

    def test_root_and_projection_identity_mismatches_fail_closed(self):
        table = {
            "schema_name": "dbo", "object_name": "Student",
            "object_id": 3, "object_type": "USER_TABLE",
        }
        columns = (
            {**table, "column_name": "StudentId", "column_id": 1, "is_computed": False, "is_hidden": False},
            {**table, "column_name": "OtherId", "column_id": 2, "is_computed": False, "is_hidden": False},
        )
        for updates in (
            {"object_id": 4, "object_type": "USER_TABLE"},
            {"object_id": 3, "object_type": "VIEW"},
            {"object_id": None, "object_name": "student", "object_type": "USER_TABLE"},
        ):
            with self.subTest(updates=updates):
                decision = self.decide(**{
                    "schema_name": "dbo", "object_name": "Student", "object_id": 3,
                    "object_type": "USER_TABLE", "tables": (table,), "views": (),
                    "dependencies": (), "columns": columns,
                    "proof_context": DataReadProofContext(
                        "COLUMN_PROFILE", projected_columns=("StudentId",),
                        column_ids=(1,),
                    ),
                    **updates,
                })
                self.assertFalse(decision.allowed)
                self.assertIn("ROOT_OBJECT_MISSING_OR_AMBIGUOUS", decision.reasons)

        mismatched_projection = self.decide(
            schema_name="dbo", object_name="Student", object_id=3,
            object_type="USER_TABLE", tables=(table,), views=(),
            dependencies=(), columns=columns,
            proof_context=DataReadProofContext(
                "COLUMN_PROFILE", projected_columns=("StudentId",),
                column_ids=(2,),
            ),
        )
        self.assertFalse(mismatched_projection.allowed)
        self.assertIn(
            "PROJECTED_COLUMN_IDENTITY_MISMATCH",
            mismatched_projection.reasons,
        )

    def test_unresolved_target_minor_id_and_projection_specific_cache_are_safe(self):
        table = {
            "schema_name": "dbo", "object_name": "Student",
            "object_id": 3, "object_type": "USER_TABLE",
        }
        columns = (
            {**table, "column_name": "StudentId", "column_id": 1, "is_computed": False, "is_hidden": False},
            {**table, "column_name": "RemoteComputed", "column_id": 2, "computed_definition": "dbo.LocalFn()", "is_computed": True, "is_hidden": False},
        )
        missing_minor = self.decide(
            dependencies=({
                "source_object_id": 1, "referenced_id": 3,
                "target_schema": "dbo", "target_object": "Student",
                "target_column_id": 99,
            },),
            columns=columns,
        )
        self.assertFalse(missing_minor.allowed)
        self.assertIn("PROJECTED_COLUMN_MISSING_OR_AMBIGUOUS", missing_minor.reasons)

        common = dict(
            schema_name="dbo", object_name="Student", object_id=3,
            object_type="USER_TABLE", tables=(table,), views=(), columns=columns,
            dependencies=({
                "source_object_id": 3, "source_column_id": 2,
                "target_database": "OtherDb", "target_schema": "dbo",
                "target_object": "RemoteFunction",
            },),
        )
        safe = self.decide(
            **common,
            proof_context=DataReadProofContext(
                "COLUMN_PROFILE", projected_columns=("StudentId",), column_ids=(1,),
            ),
        )
        unsafe = self.decide(
            **common,
            proof_context=DataReadProofContext(
                "COLUMN_PROFILE", projected_columns=("RemoteComputed",), column_ids=(2,),
            ),
        )
        self.assertTrue(safe.allowed)
        self.assertFalse(unsafe.allowed)
        self.assertIn("CROSS_DATABASE_DEPENDENCY", unsafe.reasons)

    def test_view_computed_column_udf_remote_chain_is_denied_before_sample_plan(self):
        views = ({
            "schema_name": "reporting", "object_name": "ComputedView",
            "object_id": 10, "object_type": "VIEW",
            "definition_available": True,
            "definition_sanitized": "SELECT DerivedValue FROM dbo.BaseTable",
        },)
        tables = ({
            "schema_name": "dbo", "object_name": "BaseTable",
            "object_id": 20, "object_type": "USER_TABLE",
        },)
        functions = ({
            "schema_name": "dbo", "object_name": "LocalFn", "object_id": 30,
            "object_type": "SQL_SCALAR_FUNCTION", "definition_available": True,
            "definition_sanitized": "RETURN 1",
        },)
        columns = (
            {"schema_name": "reporting", "object_name": "ComputedView", "object_id": 10, "column_name": "DerivedValue", "column_id": 1, "is_computed": False, "is_hidden": False},
            {"schema_name": "dbo", "object_name": "BaseTable", "object_id": 20, "column_name": "DerivedValue", "column_id": 2, "computed_definition": "dbo.LocalFn()", "is_computed": True, "is_hidden": False},
        )
        dependencies = (
            {"source_object_id": 10, "source_column_id": 1, "referenced_id": 20, "target_schema": "dbo", "target_object": "BaseTable", "target_column_id": 2, "target_column": "DerivedValue"},
            {"source_object_id": 20, "source_column_id": 2, "referenced_id": 30, "target_schema": "dbo", "target_object": "LocalFn"},
            {"source_object_id": 30, "target_database": "OtherDb", "target_schema": "dbo", "target_object": "RemoteTable"},
        )
        decision = self.decide(
            schema_name="reporting", object_name="ComputedView", object_id=10,
            object_type="VIEW", views=views, tables=tables,
            functions=functions, columns=columns, dependencies=dependencies,
            proof_context=DataReadProofContext(
                "BOUNDED_SAMPLE", projected_columns=("DerivedValue",),
            ),
        )
        plan = build_sample_plan(
            schema_name="reporting", object_name="ComputedView", object_type="VIEW",
            requested_rows=5, sample_tables=False, sample_views=True,
            sample_large_tables=False, estimated_rows=None,
            profile_large_table_threshold=10, read_safety=decision,
            projection_columns=("DerivedValue",),
        )
        self.assertFalse(decision.allowed)
        self.assertIn("CROSS_DATABASE_DEPENDENCY", decision.reasons)
        self.assertFalse(plan.enabled)
        self.assertEqual(plan.sql, "")

    def test_indirect_computed_chain_never_reaches_production_sample_driver(self):
        with tempfile.TemporaryDirectory() as directory:
            run = SequentialRun(Settings(
                server="sql01", databases=("School",),
                output_root=Path(directory) / "output",
                discovery_mode="safe-profile", sample_tables=False,
                sample_views=True,
            ), "School")
            run.data = {
                "views": [{
                    "schema_name": "reporting", "object_name": "ComputedView",
                    "object_id": 10, "object_type": "VIEW",
                    "definition_available": True,
                    "definition_sanitized": "SELECT DerivedValue FROM dbo.BaseTable",
                }],
                "tables": [{
                    "schema_name": "dbo", "object_name": "BaseTable",
                    "object_id": 20, "object_type": "USER_TABLE",
                }],
                "functions": [{
                    "schema_name": "dbo", "object_name": "LocalFn",
                    "object_id": 30, "object_type": "SQL_SCALAR_FUNCTION",
                    "definition_available": True, "definition_sanitized": "RETURN 1",
                }],
                "columns": [
                    {"schema_name": "reporting", "object_name": "ComputedView", "object_type": "VIEW", "object_id": 10, "column_name": "DerivedValue", "column_id": 1, "data_type": "int", "is_computed": False, "is_hidden": False},
                    {"schema_name": "dbo", "object_name": "BaseTable", "object_type": "USER_TABLE", "object_id": 20, "column_name": "DerivedValue", "column_id": 2, "computed_definition": "dbo.LocalFn()", "data_type": "int", "is_computed": True, "is_hidden": False},
                ],
                "dependencies": [
                    {"source_object_id": 10, "source_column_id": 1, "referenced_id": 20, "target_schema": "dbo", "target_object": "BaseTable", "target_column_id": 2, "target_column": "DerivedValue"},
                    {"source_object_id": 20, "source_column_id": 2, "referenced_id": 30, "target_schema": "dbo", "target_object": "LocalFn"},
                    {"source_object_id": 30, "target_database": "OtherDb", "target_schema": "dbo", "target_object": "RemoteTable"},
                ],
                "synonyms": [], "external_tables": [],
                "security_predicates": [], "static_references": [],
                "table_sizes": [], "primary_keys": [], "indexes": [],
                "extended_properties": [],
            }
            run.fetch_dynamic = MagicMock(
                side_effect=AssertionError("unsafe sample reached driver boundary"),
            )
            observe_fixture_catalogues(run)
            run.prompt08_samples()
            run.fetch_dynamic.assert_not_called()
            view_row = next(
                row for row in run.data["sample_index"]
                if row["object_name"] == "ComputedView"
            )
            self.assertIn("CROSS_DATABASE_DEPENDENCY", view_row["eligibility_reason"])
            self.assertNotIn("OtherDb", view_row["eligibility_reason"])

            full_run = SequentialRun(Settings(
                server="sql01", databases=("School",),
                output_root=Path(directory) / "full-output",
                discovery_mode="full-readonly", sample_tables=False,
                sample_views=True,
            ), "School")
            full_run.data = run.data
            full_run.fetch_dynamic = MagicMock(
                side_effect=AssertionError("unsafe full sample reached driver boundary"),
            )
            observe_fixture_catalogues(full_run)
            full_run.prompt08_samples()
            full_run.fetch_dynamic.assert_not_called()
            full_view_row = next(
                row for row in full_run.data["sample_index"]
                if row["object_name"] == "ComputedView"
            )
            self.assertIn(
                "CROSS_DATABASE_DEPENDENCY",
                full_view_row["eligibility_reason"],
            )

    def test_complete_local_computed_chain_is_allowed(self):
        decision = self.decide(
            schema_name="reporting", object_name="ComputedView", object_id=10,
            object_type="VIEW",
            views=({
                "schema_name": "reporting", "object_name": "ComputedView",
                "object_id": 10, "object_type": "VIEW",
                "definition_available": True,
                "definition_sanitized": "SELECT DerivedValue FROM dbo.BaseTable",
            },),
            tables=(
                {"schema_name": "dbo", "object_name": "BaseTable", "object_id": 20, "object_type": "USER_TABLE"},
                {"schema_name": "dbo", "object_name": "Lookup", "object_id": 40, "object_type": "USER_TABLE"},
            ),
            functions=({
                "schema_name": "dbo", "object_name": "LocalFn", "object_id": 30,
                "object_type": "SQL_SCALAR_FUNCTION", "definition_available": True,
                "definition_sanitized": "RETURN (SELECT Value FROM dbo.Lookup)",
            },),
            columns=(
                {"schema_name": "reporting", "object_name": "ComputedView", "object_id": 10, "column_name": "DerivedValue", "column_id": 1, "is_computed": False, "is_hidden": False},
                {"schema_name": "dbo", "object_name": "BaseTable", "object_id": 20, "column_name": "DerivedValue", "column_id": 2, "computed_definition": "dbo.LocalFn()", "is_computed": True, "is_hidden": False},
                {"schema_name": "dbo", "object_name": "Lookup", "object_id": 40, "column_name": "Value", "column_id": 1, "is_computed": False, "is_hidden": False},
            ),
            dependencies=(
                {"source_object_id": 10, "source_column_id": 1, "referenced_id": 20, "target_schema": "dbo", "target_object": "BaseTable", "target_column_id": 2},
                {"source_object_id": 20, "source_column_id": 2, "referenced_id": 30, "target_schema": "dbo", "target_object": "LocalFn"},
                {"source_object_id": 30, "referenced_id": 40, "target_schema": "dbo", "target_object": "Lookup", "target_column_id": 1},
            ),
            proof_context=DataReadProofContext(
                "BOUNDED_SAMPLE", projected_columns=("DerivedValue",),
            ),
        )
        self.assertTrue(decision.allowed)

    def test_rls_denial_precedes_profile_count_sample_and_relationship_driver_calls(self):
        with tempfile.TemporaryDirectory() as directory:
            run = SequentialRun(Settings(
                server="sql01", databases=("School",),
                output_root=Path(directory) / "output",
                discovery_mode="full-readonly", profile_exact_row_counts=True,
                sample_tables=True,
            ), "School")
            columns = [
                {"schema_name": "dbo", "object_name": "Student", "object_type": "USER_TABLE", "object_id": 1, "column_name": "SchoolId", "column_id": 1, "data_type": "int", "is_computed": False, "is_hidden": False},
                {"schema_name": "dbo", "object_name": "School", "object_type": "USER_TABLE", "object_id": 2, "column_name": "SchoolId", "column_id": 1, "data_type": "int", "is_computed": False, "is_hidden": False},
            ]
            run.data = {
                "columns": columns[:1],
                "tables": [{"schema_name": "dbo", "object_name": "Student", "object_id": 1}],
                "table_sizes": [{"schema_name": "dbo", "object_name": "Student", "row_count": 1}],
                "primary_keys": [], "foreign_keys": [], "indexes": [],
                "extended_properties": [], "dependencies": [], "synonyms": [],
                "views": [], "functions": [], "external_tables": [],
                "security_predicates": [{"target_object_id": 1, "is_enabled": True}],
            }
            run.fetch_dynamic = MagicMock(side_effect=AssertionError("RLS table queried"))
            observe_fixture_catalogues(run)
            run.prompt06_size_shape()
            observe_fixture_catalogues(run)
            run.prompt07_profile()
            observe_fixture_catalogues(run)
            run.prompt08_samples()
            run.fetch_dynamic.assert_not_called()
            self.assertIn("ROW_LEVEL_SECURITY_PREDICATE", run.data["table_shape"][0]["read_safety_reason"])
            self.assertIn("ROW_LEVEL_SECURITY_PREDICATE", run.data["column_profile"][0]["read_safety_reason"])
            self.assertIn("ROW_LEVEL_SECURITY_PREDICATE", run.data["sample_index"][0]["eligibility_reason"])

            run.data.update({
                "columns": columns,
                "tables": [
                    {"schema_name": "dbo", "object_name": "Student", "object_id": 1},
                    {"schema_name": "dbo", "object_name": "School", "object_id": 2},
                ],
                "table_sizes": [
                    {"schema_name": "dbo", "object_name": "Student", "row_count": 1},
                    {"schema_name": "dbo", "object_name": "School", "row_count": 1},
                ],
                "foreign_keys": [{
                    "source_schema": "dbo", "source_object": "Student",
                    "source_column": "SchoolId", "target_schema": "dbo",
                    "target_object": "School", "target_column": "SchoolId",
                    "constraint_name": "FK_Student_School", "constraint_column_id": 1,
                }],
                "primary_keys": [{
                    "schema_name": "dbo", "object_name": "School",
                    "column_name": "SchoolId", "constraint_name": "PK_School",
                }],
            })
            observe_fixture_catalogues(run)
            run.prompt10_relationships()
            run.fetch_dynamic.assert_not_called()
            self.assertIn("ROW_LEVEL_SECURITY_PREDICATE", run.data["relationship_cardinality"][0]["validation_status"])


if __name__ == "__main__":
    unittest.main()
