from datetime import date, datetime, time, timezone
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock

from read_safety_test_support import observe_fixture_catalogues

from mssql_database_documenter.config import Settings
from mssql_database_documenter.fullrun import SequentialRun
from mssql_database_documenter.profiling.extrema import (
    EXTREMA_SEMANTICS_VERSION,
    extrema_plan,
    extrema_select_sql,
    serialize_extremum,
)
from mssql_database_documenter.safety import validate_read_only_sql
from mssql_database_documenter.queries import METADATA_QUERIES


class ProfilingExtremaTests(unittest.TestCase):
    def test_native_orderable_type_matrix_and_alias_base_type(self) -> None:
        native_types = (
            "tinyint", "smallint", "int", "bigint", "decimal", "numeric",
            "money", "smallmoney", "float", "real", "date", "datetime",
            "datetime2", "smalldatetime", "time", "datetimeoffset",
            "char", "varchar", "nchar", "nvarchar",
        )
        for data_type in native_types:
            with self.subTest(data_type=data_type):
                plan = extrema_plan("[Value]", data_type)
                self.assertTrue(plan.supported)
                if data_type in {"char", "varchar", "nchar", "nvarchar"}:
                    self.assertIn("CONVERT(nvarchar(4000), MIN([Value]))", plan.minimum_expression)
                    self.assertNotIn("MIN(CONVERT", plan.minimum_expression)
                    self.assertIn("minimum_value_source_utf16_units", extrema_select_sql(plan))
                else:
                    self.assertEqual(plan.minimum_expression, "MIN([Value])")
                    self.assertEqual(plan.maximum_expression, "MAX([Value])")
                    self.assertNotIn("nvarchar(4000)", extrema_select_sql(plan).casefold())
                validate_read_only_sql(f"SELECT {extrema_select_sql(plan)} FROM [dbo].[Fixture]")

        alias = extrema_plan("[Amount]", "SchoolMoney", "decimal")
        self.assertEqual(alias.declared_type, "schoolmoney")
        self.assertEqual(alias.base_type, "decimal")
        self.assertTrue(alias.supported)
        self.assertEqual(alias.serialization, "EXACT_DECIMAL_TEXT")

        columns_query = next(query for query in METADATA_QUERIES if query.name == "columns")
        self.assertIn("system_data_type", columns_query.columns)
        self.assertIn("ty.is_user_defined = 1 AND ty.is_assembly_type = 0", columns_query.sql)
        self.assertIn("bt.name", columns_query.sql)

    def test_bit_and_unsupported_specialized_type_policy(self) -> None:
        bit = extrema_plan("[Enabled]", "bit")
        self.assertTrue(bit.supported)
        self.assertIn("MIN(CONVERT(tinyint, [Enabled]))", bit.minimum_expression)
        self.assertEqual(serialize_extremum(False, bit), "0")
        self.assertEqual(serialize_extremum(True, bit), "1")
        validate_read_only_sql(f"SELECT {extrema_select_sql(bit)} FROM [dbo].[Fixture]")

        for data_type in ("uniqueidentifier", "xml", "geography", "geometry", "hierarchyid", "varbinary", "sql_variant"):
            with self.subTest(data_type=data_type):
                plan = extrema_plan("[Value]", data_type)
                self.assertFalse(plan.supported)
                self.assertEqual(plan.semantics, "UNSUPPORTED")
                self.assertEqual(serialize_extremum("not-persisted", plan), "")

    def test_lossless_and_stable_serialization_fixtures(self) -> None:
        integer = extrema_plan("[Value]", "bigint")
        values = (2, 10, 100, -100, 0)
        self.assertEqual(serialize_extremum(min(values), integer), "-100")
        self.assertEqual(serialize_extremum(max(values), integer), "100")

        decimal_plan = extrema_plan("[Value]", "numeric")
        self.assertEqual(serialize_extremum(Decimal("-12345678901234567890.0012300"), decimal_plan), "-12345678901234567890.0012300")
        self.assertEqual(serialize_extremum(Decimal("99999999999999999999.999999"), decimal_plan), "99999999999999999999.999999")

        temporal = extrema_plan("[Value]", "datetimeoffset")
        self.assertEqual(serialize_extremum(date(2026, 12, 14), temporal), "2026-12-14")
        self.assertEqual(serialize_extremum(time(8, 9, 10, 123456), temporal), "08:09:10.123456")
        self.assertEqual(
            serialize_extremum(datetime(2026, 12, 14, 8, 9, 10, 123456, tzinfo=timezone.utc), temporal),
            "2026-12-14T08:09:10.123456+00:00",
        )

        text = extrema_plan("[Value]", "nvarchar")
        long_non_ascii = "विद्यालय-Ångström-" + ("界" * 5000)
        bounded = long_non_ascii[:4000]
        self.assertEqual(serialize_extremum(bounded, text), bounded)
        self.assertEqual(text.serialization, "BOUNDED_NVARCHAR_4000")

    def _run(self, data_type: str, result: dict[str, object], *, system_data_type: str = "") -> tuple[SequentialRun, str]:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        run = SequentialRun(
            Settings(
                server="sql01", databases=("School",),
                output_root=Path(temporary.name) / "output",
                discovery_mode="safe-profile",
            ),
            "School",
        )
        run.data = {
            "columns": [{
                "schema_name": "dbo", "object_name": "Fixture", "column_name": "Value",
                "data_type": data_type, "system_data_type": system_data_type,
                "object_type": "USER_TABLE", "object_id": 1,
                "is_computed": False, "is_hidden": False, "column_id": 1,
            }],
            "table_sizes": [{"schema_name": "dbo", "object_name": "Fixture", "row_count": int(result.get("total_rows") or 0)}],
            "extended_properties": [], "tables": [{"schema_name": "dbo", "object_name": "Fixture", "object_id": 1}],
            "views": [], "functions": [], "dependencies": [], "synonyms": [],
            "external_tables": [], "security_predicates": [],
        }

        def fetch(sql: str, **_kwargs: object) -> list[dict[str, object]]:
            self.assertIn("MIN([Value])", sql)
            self.assertIn("MAX([Value])", sql)
            self.assertNotIn("MIN(CONVERT(nvarchar", sql)
            validate_read_only_sql(sql)
            return [result]

        run.fetch_dynamic = MagicMock(side_effect=fetch)
        observe_fixture_catalogues(run)
        run.prompt07_profile()
        return run, run.fetch_dynamic.call_args_list[0].args[0]

    def test_stage_uses_native_decimal_then_serializes_exactly(self) -> None:
        run, sql = self._run("SchoolAmount", {
            "total_rows": 3, "non_null_count": 3, "distinct_count": 999,
            "minimum_value": Decimal("-10.2500"), "maximum_value": Decimal("100.0001"),
            "zero_count": 0, "negative_count": 1,
            "average_numeric": 29.9167, "standard_deviation_numeric": 57.0,
        }, system_data_type="decimal")
        row = run.data["column_profile"][0]
        self.assertIn("MIN([Value])", sql)
        self.assertEqual(row["minimum_value"], "-10.2500")
        self.assertEqual(row["maximum_value"], "100.0001")
        self.assertEqual(row["extrema_status"], "AVAILABLE")
        self.assertEqual(row["extrema_semantics_version"], EXTREMA_SEMANTICS_VERSION)
        self.assertEqual(row["extrema_base_type"], "decimal")

    def test_empty_or_all_null_keeps_other_metrics_and_truthful_extrema_status(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        run = SequentialRun(Settings(server="sql01", databases=("School",), output_root=Path(temporary.name) / "output", discovery_mode="safe-profile"), "School")
        run.data = {
            "columns": [{"schema_name": "dbo", "object_name": "Fixture", "object_id": 1, "column_name": "Value", "data_type": "int", "object_type": "USER_TABLE", "is_computed": False, "is_hidden": False, "column_id": 1}],
            "table_sizes": [{"schema_name": "dbo", "object_name": "Fixture", "row_count": 0}],
            "extended_properties": [], "tables": [{"schema_name": "dbo", "object_name": "Fixture", "object_id": 1}],
            "views": [], "functions": [], "dependencies": [], "synonyms": [],
            "external_tables": [], "security_predicates": [],
        }
        run.fetch_dynamic = MagicMock(side_effect=[[
            {"total_rows": 0, "non_null_count": 0, "distinct_count": 0, "minimum_value": None, "maximum_value": None, "zero_count": 0, "negative_count": 0, "average_numeric": None, "standard_deviation_numeric": None}
        ], []])
        observe_fixture_catalogues(run)
        run.prompt07_profile()
        row = run.data["column_profile"][0]
        self.assertEqual(row["profile_status"], "PROFILED")
        self.assertEqual(row["total_rows"], 0)
        self.assertEqual(row["null_percent"], 0.0)
        self.assertEqual(row["extrema_status"], "NO_NON_NULL_VALUES")
        self.assertEqual((row["minimum_value"], row["maximum_value"]), ("", ""))

    def test_unsupported_extrema_preserve_safe_count_metrics(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        run = SequentialRun(Settings(server="sql01", databases=("School",), output_root=Path(temporary.name) / "output", discovery_mode="safe-profile"), "School")
        run.data = {
            "columns": [{"schema_name": "dbo", "object_name": "Fixture", "object_id": 1, "column_name": "Value", "data_type": "uniqueidentifier", "system_data_type": "uniqueidentifier", "object_type": "USER_TABLE", "is_computed": False, "is_hidden": False, "column_id": 1}],
            "table_sizes": [{"schema_name": "dbo", "object_name": "Fixture", "row_count": 1}],
            "extended_properties": [], "tables": [{"schema_name": "dbo", "object_name": "Fixture", "object_id": 1}],
            "views": [], "functions": [], "dependencies": [], "synonyms": [],
            "external_tables": [], "security_predicates": [],
        }

        def fetch(sql: str, **_kwargs: object) -> list[dict[str, object]]:
            self.assertIn("CAST(NULL AS nvarchar(1)) AS minimum_value", sql)
            validate_read_only_sql(sql)
            return [{"total_rows": 1, "non_null_count": 1, "distinct_count": 1, "minimum_value": None, "maximum_value": None}]

        run.fetch_dynamic = MagicMock(side_effect=fetch)
        observe_fixture_catalogues(run)
        run.prompt07_profile()
        row = run.data["column_profile"][0]
        self.assertEqual(row["profile_status"], "PROFILED")
        self.assertEqual(row["total_rows"], 1)
        self.assertEqual(row["distinct_count"], 1)
        self.assertEqual(row["extrema_status"], "UNSUPPORTED_TYPE")
        self.assertEqual((row["minimum_value"], row["maximum_value"]), ("", ""))

    def test_custom_clr_column_remains_skipped_without_query(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        run = SequentialRun(Settings(server="sql01", databases=("School",), output_root=Path(temporary.name) / "output", discovery_mode="safe-profile"), "School")
        run.data = {
            "columns": [{"schema_name": "dbo", "object_name": "Fixture", "column_name": "Value", "data_type": "CustomClr", "system_data_type": "CustomClr", "is_assembly_type": True, "object_type": "USER_TABLE", "is_computed": False, "column_id": 1}],
            "table_sizes": [{"schema_name": "dbo", "object_name": "Fixture", "row_count": 1}], "extended_properties": [],
        }
        run.fetch_dynamic = MagicMock(side_effect=AssertionError("CLR column queried"))
        observe_fixture_catalogues(run)
        run.prompt07_profile()
        row = run.data["column_profile"][0]
        self.assertEqual(row["profile_status"], "SKIPPED_FOR_SAFETY_OR_TYPE")
        self.assertEqual(row["extrema_status"], "UNSUPPORTED_TYPE")
        run.fetch_dynamic.assert_not_called()

    def test_distribution_is_native_and_hard_bounded(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        run = SequentialRun(Settings(server="sql01", databases=("School",), output_root=Path(temporary.name) / "output", discovery_mode="safe-profile", profile_max_distinct_values=2), "School")
        run.data = {
            "columns": [{"schema_name": "dbo", "object_name": "Fixture", "object_id": 1, "column_name": "Value", "data_type": "nvarchar", "object_type": "USER_TABLE", "is_computed": False, "is_hidden": False, "column_id": 1}],
            "table_sizes": [{"schema_name": "dbo", "object_name": "Fixture", "row_count": 3}],
            "extended_properties": [], "tables": [{"schema_name": "dbo", "object_name": "Fixture", "object_id": 1}],
            "views": [], "functions": [], "dependencies": [], "synonyms": [],
            "external_tables": [], "security_predicates": [],
        }
        long_value = "é" * 5001
        bounded_value = long_value[:4000]
        run.fetch_dynamic = MagicMock(side_effect=[[
            {"total_rows": 3, "non_null_count": 3, "distinct_count": 2, "minimum_value": "A", "maximum_value": bounded_value, "minimum_value_source_utf16_units": 1, "maximum_value_source_utf16_units": 5001, "empty_string_count": 0, "whitespace_string_count": 0, "minimum_length": 1, "maximum_length": 5001}
        ], [{"value": bounded_value, "value_source_utf16_units": 5001, "value_count": 2}, {"value": "A", "value_source_utf16_units": 1, "value_count": 1}]])
        observe_fixture_catalogues(run)
        run.prompt07_profile()
        distribution_sql = run.fetch_dynamic.call_args_list[1].args[0]
        self.assertIn("SELECT TOP (3) CONVERT(nvarchar(4000), [Value]) AS value", distribution_sql)
        self.assertIn("GROUP BY [Value]", distribution_sql)
        validate_read_only_sql(distribution_sql)
        self.assertEqual(run.data["column_profile"][0]["extrema_status"], "AVAILABLE_BOUNDED_TRUNCATED")
        self.assertTrue(run.data["column_profile"][0]["extrema_truncated"])
        self.assertEqual(run.data["low_cardinality_values"][0]["value"], bounded_value)
        self.assertTrue(run.data["low_cardinality_values"][0]["value_truncated"])


if __name__ == "__main__":
    unittest.main()
