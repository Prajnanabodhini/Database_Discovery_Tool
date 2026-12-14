# Prompt 10 - Exception-safe SQL connection cleanup

**Prerequisite:** 09 accepted. **Finding:** A-08 (P2). **Acceptance:** X01-X06. **Suggested commit:** `fix: guarantee connection close on rollback and setup failures`.

## Problem

At the baseline the connection context manager calls rollback and close sequentially in `finally`; if rollback raises, close is skipped. Setting the connection timeout can fail before entering the protected block. Cleanup failure can also obscure the primary discovery error.

## Required implementation

- Inspect `connection.py` and all callers (CLI connection check, inventory, fullrun, Web jobs). Keep pyodbc lazy import, ODBC escaping, read-only intent, autocommit disabled, configured timeouts, auth modes and allowlist from Prompt 08. Never commit a database transaction or add write capability.
- Establish cleanup as soon as the driver returns a connection, before operations that may fail (e.g. setting query timeout). On any exit, including setup failure, normal completion, body exception and cancellation, attempt rollback where a connection was acquired and guarantee close is attempted exactly once even if rollback fails. No cleanup on a nonexistent connection. If a cursor close is needed under existing driver semantics, avoid double close or masking errors; connection remains the final resource boundary.
- Define exception precedence: preserve the primary operation/setup error when present; attach/report sanitized secondary cleanup diagnostics without replacing the primary cause. If no primary error exists, surface rollback/close failure truthfully (do not report a clean successful run). If rollback and close both fail, retain useful sanitized diagnostics. Handle BaseException/cancellation without swallowing interrupts. Do not log raw connection strings or driver exception secrets. Use existing redaction/sanitized reporting at boundaries.
- Ensure caller lifecycle from Prompt 09 records cleanup failures appropriately. Do not retry a failed discovery automatically or open a second connection as cleanup. Maintain rollback/close even when user-data operations are skipped; no external traversal.

## Regression tests (mock driver/connection)

- Connect fails before acquisition; timeout property assignment fails after acquisition; normal exit; query/body raises; cancellation/interrupt; rollback raises; close raises; both raise; primary plus cleanup failures. Verify calls/order, exactly-once close attempt, primary exception precedence and sanitized diagnostics.
- Check pyodbc connect receives `autocommit=False`, correct ApplicationIntent/timeouts/auth; no commit or extra connection. Patch real driver to prove zero network activity. Verify inventory/fullrun/CLI/Web propagate truthful status without credentials.
- Existing connection tests and protected safety/allowlist/lifecycle regressions pass.

## Gate

Show red/green failing rollback test, fault-injection matrix, primary error behavior and unchanged read-only connection string contract. No live connection. STOP.
