"""Positive catalogue observations for explicitly complete synthetic fixtures."""

from collections import Counter


def column_count_fixture(objects, columns):
    counts = Counter(column["object_id"] for column in columns)
    return [{**row, "read_proof_column_count": counts[row["object_id"]]} for row in objects]


def observe_fixture_catalogues(run):
    run.data["connection_capabilities"] = [{
        "query": "connection_identity",
        "rows": [{"database_name": run.database, "has_view_definition": True}],
    }]
    for name in ("tables", "views"):
        if name in run.data:
            run.data[name] = column_count_fixture(run.data[name], run.data.get("columns", ()))
    run.read_safety_catalogues = {
        "connection_identity",
        *(run.data.keys() & {"tables", "columns", "views", "functions", "synonyms", "external_tables", "security_predicates", "dependencies"}),
    }
