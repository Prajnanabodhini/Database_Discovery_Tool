# Prompt 05 - Fail-closed masked_only sample exports

**Prerequisite:** 04 accepted. **Finding:** A-03 (P1). **Acceptance:** P10-P15. **Suggested commit:** `fix: pseudonymize unknown sample values in Git handoffs`.

## Problem

At the audited baseline `_sanitize_sample()` forwards the stored category to `mask_value()`, which preserves `Unknown` and `Non-sensitive`. The sanitizer's contract says every nonempty sample cell is masked. Missing or incomplete classification cannot authorize raw publication.

## Required design

- Separate local classification/masking from publication sample policy. Local samples can retain policy-approved data for local analysis; `masked_only` is strictly publication-safe in the sense of the selected contract, not anonymity. Under `exclude`, omit every actual sample payload and derivative copy (Prompt 04); do not remove coverage/control artifacts unnecessarily.
- For `masked_only`, transform every nonempty sample value, including `Unknown`, `Non-sensitive`, absent classification, invalid categories, arbitrary numeric/date identifiers, booleans, binary, and values in unexpected columns. Preserve blank/null semantics; handle zero/false as nonempty. Credentials must be redacted; binary must be redacted; other values pseudonymized or withheld. A reviewed `Non-sensitive` profile override is not permission to preserve a sample cell under `masked_only`. Do not use raw sample labels in errors, diagnostics or policy files. Handle malformed rows, duplicate headers and mismatched schemas by rejecting or safely omitting; never silently publish.
- Decide and document treatment of already-masked values. Avoid representing a masked token as proof of prior source safety without provenance. Use a well-defined export-scoped pseudonymization strategy; avoid exposing secret keys/salts and avoid predictable hashes if low-entropy data is at risk. Do not introduce a persistent secret dependency merely for this remediation without owner approval. Do not promise irreversible anonymization, cross-run identity linkage or cross-database equivalence. Preserve existing comparison expectations unless explicitly revised.
- Independent publication verifier must inspect every sample payload cell and derivative representation using the selected policy, including unknown/no-classification paths. Validate classification/coverage metadata where required and reject raw or malformed payloads even when the exporter claims PASS. Validate policy counts and checksums. Keep original evidence untouched and preserve staged privacy handling from Prompt 04.
- Review earlier persistence/reconciliation paths for any pre-final sensitive raw write; report and correct a direct violation of the existing masking invariant if found, with synthetic partial/cancelled-run tests. Do not imply unknown local content is publication safe. Avoid broad unrelated classifier redesign.

## Tests

- Unknown and explicitly non-sensitive text, numeric ID, date, zero, false, Unicode, missing/invalid category, short value, empty/null, binary and credential synthetic cases. Assert every nonempty disallowed value transformed; assert stable/consistent documented behavior as applicable.
- Include known legacy names and reviewed overrides to show no downgrade of existing rules. Test untrusted input that resembles a masking token; ensure provenance and policy validation cannot be bypassed.
- Real reporting-generated derivative sample rows: no raw canary in exported CSV/Markdown/HTML/JSON; source hash equality; no DB calls.
- Independent audit rejects manually tampered sample payload or derivative, missing classification if required by contract, invalid policy, malformed CSV, mismatched row width; failed export never becomes visible.
- Exclude/default policy and both profile policies remain correct; no raw policy, no accidental runtime roots, no source mutation.

## Gate

Demonstrate red/green reproducer, complete export policy matrix, independent verifier rejection of raw canaries, manifest/checksum correctness, and documented distinction between local data, pseudonymized samples and public release. STOP.
