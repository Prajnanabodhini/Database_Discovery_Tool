# Independent audit findings and baseline references

**Reference:** merged v3.1.1 SHA `7259de1ebfc32aee6b24105685de40fc7edcb760`. Source links below are pinned to that SHA. These are source-level findings identified in the previous audit, not independently reproduced runtime failures. Revalidate them at actual HEAD and create synthetic regression tests before changing code. Do not treat the proposed fixes as already implemented.

| ID | Priority | Finding | Baseline source |
|---|---|---|---|
| A-01 | P1 | Direct-only view dependency inspection may approve a nested external/opaque path | [sampler.py 75-172](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/profiling/sampler.py#L75-L172), [profiling/stages.py 165-221](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/profiling/stages.py#L165-L221) |
| A-02 | P1 | Derivative Markdown includes profile extrema/sample values that CSV-only export transformations may leave intact | [reporting/stages.py 353-384](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/reporting/stages.py#L353-L384), [git_export.py 336-376](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/git_export.py#L336-L376), [evidence_safety.py 233-277](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/evidence_safety.py#L233-L277) |
| A-03 | P1 | `masked_only` may preserve unknown/non-sensitive cells | [git_export.py 189-204](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/git_export.py#L189-L204), [sensitivity.py 136-146](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/profiling/sensitivity.py#L136-L146) |
| A-04 | P2 | File-existence availability can mistake skipped/inaccessible placeholders for empty catalogues | [reporting/stages.py 225-238](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/reporting/stages.py#L225-L238), [comparison/engine.py 128-147](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/comparison/engine.py#L128-L147) |
| A-05 | P2 | Lexical extrema after converting native values to nvarchar can misorder numbers | [profiling/stages.py 326-333](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/profiling/stages.py#L326-L333) |
| A-06 | P2 | CLI database override replaces configured list without membership check | [config.py 195-201](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/config.py#L195-L201), [cli.py 140](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/cli.py#L140) |
| A-07 | P2 | Successful early stop may be labelled completed full discovery | [reporting/stages.py 36-53](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/reporting/stages.py#L36-L53), [fullrun.py 279-326](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/fullrun.py#L279-L326) |
| A-08 | P2 | Rollback failure skips close; setup failure may bypass cleanup | [connection.py](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/src/mssql_database_documenter/connection.py) |

## Historical verification context

The prior audit reconstructed an inventory of 209 tracked files from commit patches, examined four prompt-pack generations and ten commits, inspected critical source paths and verified CI statuses. It did not complete a manual line-by-line review, independently run the test suite or connect to SQL Server. The final merged CI run [34145428309](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/34145428309) and successful job steps were independently retrieved; detailed logs were unavailable (HTTP 410). The hardening report recorded 192 passed, 2 platform-privilege skips, 251 subtests, 35 registered SQL statements; those counts are historical, not reproduced here. Live DB1/DB2 results are documented in the historical [hardening report](https://github.com/Prajnanabodhini/Database_Discovery_Tool/blob/7259de1ebfc32aee6b24105685de40fc7edcb760/V3_1_1_HARDENING_REPORT.md), not independently rerun.

The three P1 findings indicate possible privacy/indirect-read paths; there is no proof of actual disclosure or actual remote access. The audit identified no P0, not a guarantee none exist. The pack also requests adjacent checks (computed expressions, RLS, pre-final masking, exception precedence, positive artifact contracts) only where necessary to close these findings or protect existing safety requirements. Do not treat those checks as separately confirmed defects until verified.

## Historical commit checkpoints (retrieved prior audit)

| Commit | Recorded purpose | CI |
|---|---|---|
| `1c608d1` | First commit including original and v3 prompts | No run found |
| `54477bb` | v3.1 implementation | Failed |
| `e218823` | v3.1 freeze docs | Failed |
| `cfddd59` | Windows path assertions | Passed |
| `e3041ac` | Windows gate evidence | Passed |
| `37cf80a` | Main hardening changes | Passed |
| `d47dd7b` | Offline gate docs | Passed |
| `1dc8825` | Initial run-root containment | Passed |
| `3afe99b` | Freeze evidence docs | Passed |
| `7259de1` | Merge PR #1 | Passed |

Final merge compared to `3afe99b` had no additional file changes. Historical prompt-level execution could not be established from grouped commits alone. The new pack requires scoped checkpoints when authorized. Verify current HEAD and CI before relying on any historical state.
