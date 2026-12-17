# Prompt 07 — Versioned SQL definition fingerprints and truthful difference status

**Prerequisite:** 06 accepted. **Finding:** B-05/P2 (inherited issue affecting A-04/C07). **Acceptance:** H01-H09.  
**Suggested commit subject:** fix: version literal-preserving definition fingerprints  
**Primary domains:** lineage/static_sql.py, programmable object catalogue emitters, comparison/diff.py and engine/loaders/exporters, report regeneration and privacy checks.

## Problem

The v3.1.2 hash collapses whitespace and lowercases the entire SQL definition, including quoted identifiers and string literals. Two synthetic definitions returning different literal text yielded the same digest; comparison reported UNCHANGED while showing a unified diff. This undermines source-code/SQL logic comparison for school ERP unification.

## Requirements

1. Audit every hash producer/consumer for stored procedures, views, functions, triggers and any applicable definition source; identify normalized definition text, redacted text, availability, old hash fields and comparisons. Do not execute definitions, invoke discovered code, repair invalid program objects or retrieve raw private SQL externally.
2. Specify a versioned, domain-separated deterministic fingerprint scheme (prefer exact definition content with clearly documented encoding and line-ending choice, or demonstrably safe token-aware normalization); hash the actual captured definition in memory before discarding/redacting it only if consistent with existing privacy contract. Treat literal characters/case/whitespace, escaped quote, national string literal, bracketed and quoted identifiers including escapes, comments/newlines and SQL collation assumptions carefully. A conservative exact digest may report formatting-only textual change; label as textual definition change, not semantic equivalence/behavior. Do not claim semantic equality unless proven. Do not collapse quoted content, case-sensitive identifiers or whitespace in literals to "improve" equivalence. Record algorithm/encoding/version/provenance and availability.
3. Keep sanitized definition rendering separate from comparison digest; never output raw definitions, embedded secrets, raw definition hashes in public handoff beyond approved privacy contract, or reversible content. Preserve current redaction; be cautious with low-entropy values/hashes. Definition unavailable/encrypted/permission-limited/missing must have no false equal digest; neither zero/empty hash nor same redacted text proves equality. Private local readable definition/diff permitted only under current rules.
4. Compare equal-version reliable fingerprints only as equality of captured representation; different version/legacy hash -> not comparable, unless sufficient separately proven safe exact representation and clearly recorded comparable method exists. Legacy normalization cannot recover discarded literal/identifier semantics; never recompute from sanitized text and pretend raw equivalence or silently rewrite previous manifests. If digest differs but sanitized diff empty due to redaction, label text changed with redacted/withheld difference; if sanitized diff present but comparable digest equal, mark contradiction/diagnostic unsupported instead of reporting UNCHANGED conflict. Guard against hash scheme mismatch, malformed values, omitted fields/export artifacts and category partiality.
5. Propagate scheme, definition status and reason through canonical catalogue/report, comparison, two/three-run timelines, filters and JSON/CSV/static HTML/Web UI. Preserve existing definition hash compatibility as versioned, never merge or execute definitions; no inference of business equivalence. Avoid unexplained changes to unrelated SQL Agent command hashes; if related producer has same defect report bounded remediation separately.
6. Update documentation in Prompt 10 and legacy contract in Prompt 08, with versioning and truthful error/permission cases.

## Required regressions

- Old literal case and whitespace reproducer; new digest distinguishes exact captured text and status CHANGED, with consistent sanitized diff or redaction note.
- Escaped quotes, Unicode string, bracketed/double-quoted case-distinct identifiers and meaningful whitespace; safe handling of line endings and formatting-only outside literals under documented scheme. Same bytes deterministic.
- Missing/encrypted/empty, unavailable/invalid/malformed hash, unsupported scheme, old normalized hash vs new, redacted text differences and no private literal in public-facing derivative. Verify no raw SQL execution or persistence beyond approved local contract.
- Two/three-run comparison with genuine same/different and unknown scheme; no bogus UNCHANGED/deltas/reversion; exported labels and filter totals consistent.
- Inspect all producer paths (views/procs/functions/triggers) and real producer-to-compare fixture with synthetic definitions. Keep prior definition diff tests, output integrity and privacy checks green.

**Gate:** H01-H09 individually evidenced, no definition publication, no DB. STOP.
