# Prompt 07 - Native SQL type profiling extrema

**Prerequisite:** 06 accepted. **Finding:** A-05 (P2). **Acceptance:** D01-D06. **Suggested commit:** `fix: calculate profiling extrema using native SQL types`.

## Problem

`profiling/stages.py:prompt07_profile` calculates `MIN(CONVERT(nvarchar(4000), col))` and `MAX(...)`. Numeric results may use lexical instead of numeric ordering (2, 10, 100); conversions may lose precision or truncate values. Date ordering and specialized types deserve explicit handling.

## Required implementation

- Inspect current type families, catalog type names (including alias/user-defined types), profiling policies, serialization, sensitivity classifier, comparison consumers and SQL guard. Introduce a small explicit type-aware aggregate-expression policy. For native orderable types, compute MIN/MAX on native values and serialize only after aggregation or in Python with lossless/type-appropriate representation. Preserve exact decimal/integer precision where practical; dates/times use documented stable representation including offset where applicable. Do not turn all values into float.
- For text, preserve SQL collation semantics and document them; avoid silent 4000-character truncation or record explicit bounded/truncated status where required by safety. For non-orderable/specialized types (including bit requiring special treatment, XML, spatial, binary/LOB/CLR types and others unsupported by existing policy), use an explicitly supported safe expression or omit extrema with a truthful reason. Do not run expensive or unsupported conversions just to fill a field. Do not convert binary to raw strings in published evidence.
- Keep existing thresholds, scan restrictions, type and computed-column skips, sensitivity masking before persistence, and publication sanitization. Respect Prompt 03's data-read eligibility and no-external rule. Never add live data scans in metadata modes or disable SQL validator.
- Record extrema availability/semantics separately from overall profile status when some aggregate metrics are available. Maintain existing output fields with additive metadata if needed. Review empty table, all-null, zero, negative, unsupported type, error and precision handling. Avoid misleading comparison between historical lexical extrema and corrected native extrema; use version/semantics warning or NOT_COMPARABLE for affected values, without rewriting old artifacts.
- Check distribution query limits: maintain configured/hard safety bounds, ensure no unbounded result materialization if discovered as a direct regression of this change; otherwise document separate follow-up. Do not broaden profiling workload.

## Tests (no SQL Server required)

- Query-builder tests for signed integer, bigint, decimal/numeric/money, float, date/datetime/time, datetimeoffset, strings, bit, alias/base types and unsupported types. Assert native aggregation order before conversion and valid guarded SQL. Do not use mocks that simply return a desired value regardless of query shape.
- Synthetic fixtures 2/10/100, negative values, decimals with precision, dates, null/all-null, empty, zero/false, non-ASCII text and long text. Verify serialization and statuses, and preserve other aggregate metrics.
- Verify known sensitive values never persisted raw, Prompt 04/05 export policies still work, legacy comparison extrema explicitly distinguished when required. Threshold, computed column, no-data-mode and external-gate regressions.
- If optional SQL Server integration can only be tested live, defer to separate explicitly authorized fixture database, never create fixture tables in DB1/DB2. Offline test evidence must be described as such.

## Gate

Prove corrected query semantics from generated SQL and tests; report actual database execution as NOT RUN until authorized. Keep type support/limitations clear in profile evidence and operator docs. STOP.
