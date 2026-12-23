# Operator authorization record — fill per action

This blank template conveys no approval. Do not enter passwords, hostnames, raw connection strings, student data, real SQL definitions or private file contents here. Store actual identities/configuration exclusively in secure local settings. Sanitize a public repo report; keep approvals requiring private detail privately. User may authorize one exact action or clearly bounded batch of actions; no implicit actions.

## A. Prompt/checkpoint authorization (each numbered prompt)

- Owner/operator confirmation:
- Prompt number / specific scope:
- Actual branch and current/pinned starting SHA:
- Allowed tracked paths/change purpose:
- Branch creation/switch explicitly authorized? [ ] no [ ] yes — exact scope:
- Commit/push explicitly authorized? [ ] no [ ] commit only [ ] commit + push — exact branch/paths/message:
- Evidence/result files allowed to track (sanitized only):
- Unrelated changes present? Handling agreed:
- Stop conditions, expiry/constraints:
- Approved next step only after review:

## B. DB1 authorization (Prompt 13 — independent, current)

- Alias DB1 mapped to owner-confirmed actual configured database and school (record mapping privately):
- Exact green candidate SHA and source fingerprint; CI run/job:
- Local operator/approved machine/context, least-privilege confirmation (no write probe):
- Safe window start/end (time zone), load monitor/owner contact, stop rules:
- Approved timeouts, row/sample/exact count/profile/relationship limits (must not exceed existing approved safe bounds):
- Fixed read-only identity/capability metadata check approved: [ ] yes [ ] no
- Metadata approved: [ ] yes [ ] no
- Metadata+logic approved (after metadata success): [ ] yes [ ] no
- Safe-profile approved separately after metadata+logic review: [ ] yes [ ] no
- Required safety checks, cancellation/cleanup procedure:
- New private contained run-output location alias, no public sharing:
- Full-readonly, other DB, external reads, SP/jobs, DML/DDL/admin, permission change and publication: **NOT AUTHORIZED**
- Actual authorization timestamp and explicit owner confirmation:
- Contained warning acceptance after evidence review (if any; must not waive mandatory proof):
- Actual sanitized run results and final gate status:

## C. DB2 authorization (Prompt 14 — separate from DB1)

Repeat **every item** of B for DB2 independently. Record actual distinct configured identity/mapping privately; candidate/source fingerprint unchanged since accepted DB1. Confirm DB1 private run paths/hashes preserved and no DB1 access/mutation under this gate. DB2 authorization never inherits DB1 authorization. Full-readonly and other database/external operations remain prohibited.

## D. Private local offline evidence handling (Prompts 15/16)

- Explicit permission to process approved source snapshots by alias/digest (DB1 and DB2):
- Approved output vs local comparison export / publication-specific derivative / report regeneration:
- Permitted policy combinations and output destinations inside private contained root:
- Real same-source history snapshot aliases/digests and chronology:
- No network/ODBC calls, no source mutation:
- Human review remains pending; **no public or Git publication authorization**:
- Scope, expiry, owner confirmation:

## E. Final recommendation and later action (Prompt 17)

- Exact reviewed SHA, Windows CI, evidence ledger and residual limitations accepted:
- Freeze recommendation (not deployment):
- Candidate/checkpoint authorized separately if needed:
- No merge/tag/release/deploy/publication approval included. Any later action must be separately requested and validated.
