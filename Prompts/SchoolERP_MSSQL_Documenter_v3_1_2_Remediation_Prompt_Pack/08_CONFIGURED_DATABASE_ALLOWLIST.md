# Prompt 08 - Configured database selection boundary

**Prerequisite:** 07 accepted. **Finding:** A-06 (P2). **Acceptance:** L01-L05. **Suggested commit:** `fix: enforce configured database selection across entry points`.

## Problem

At the baseline, `Settings.with_database_override` replaces the database tuple with any nonempty argument, although README says `--database` selects from the configured allowlist. Web and CLI selection semantics differ. This pack chooses the stricter documented allowlist by default; an unrestricted override would require a separate owner decision and is out of scope.

## Required implementation

- Inspect configuration resolution, single/multiple DB list parsing, `main.py`, `cli.py`, `web/api.py`, `connection.py`, inventory and fullrun entrypoints. Keep the original configured set distinct from selected target(s). Validate selection against the configured allowlist before any connection, cursor, output reservation or job submission. Reuse a central selection function, preserving exact configured identity in evidence.
- Support legitimate single/multi config, whitespace trimming at input boundary and sequential configured selections. Avoid case-folding distinct DB names blindly on case-sensitive servers; use exact match as safe default or documented unambiguous canonical matching. Reject empty, duplicate/ambiguous, unconfigured or malformed selections. Do not enumerate all server databases to resolve names. Reject without echoing credentials or sensitive configuration.
- Apply consistent boundary in CLI `--database`, Web API, and other public discovery/connection entry points; add defense in depth at the connection boundary so a caller cannot accidentally open an unapproved DB. Direct Settings construction in tests may be supported through explicit allowed configuration, not bypasses. Dry-run and offline operations must remain usable without live settings where previously supported; an invalid explicit target must not silently fall back.
- Preserve separate authorization for live operations: membership in configured allowlist is necessary, not consent to run. Never change `.env` or permission grants. Update README, help and operator docs with exact policy and how an operator explicitly changes configuration outside this tool.

## Tests

- Single configured database selects successfully; multi config selects one or sequentially uses all configured DBs; configured identity preserved. Invalid empty/unknown/case-ambiguous selection rejected (CLI and Web); duplicate configuration handled according to documented policy.
- Patch connection and directory creation to prove rejected selection makes zero connections and no runtime roots. Verify direct helper entry point cannot bypass selection policy.
- CLI wrapper forwarding, Web job API, test-connection, inventory and staged/full discovery paths share validation. No remote enumeration. Offline regeneration/comparison remain unaffected and make no DB connections.
- Error messages sanitized; no allowlist/credential exposure beyond approved local UI contract. Regress existing configuration/auth/mode tests.

## Gate

Show rejected-vs-approved synthetic calls with zero DB activity; document the deliberate strict interpretation and any compatibility effects. STOP.
