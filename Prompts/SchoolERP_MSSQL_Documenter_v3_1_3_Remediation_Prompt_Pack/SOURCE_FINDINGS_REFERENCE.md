# Source findings and traceability reference

**Reference:** independent post-merge audit, 17 December 2026. The exact original sanitized report is included as SOURCE_AUDIT_REFERENCE.md. The report is historical audit evidence, not implementation proof. Reconfirm actual checkout and source line locations in Prompt 02.

Repository: [Prajnanabodhini/Database_Discovery_Tool](https://github.com/Prajnanabodhini/Database_Discovery_Tool).  
Pinned [main commit f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b](https://github.com/Prajnanabodhini/Database_Discovery_Tool/commit/f5cb2f43fc8611c5d5d426c5def15aaa93c46d8b).  
Previous baseline 7259de1ebfc32aee6b24105685de40fc7edcb760. [Actual post-merge Windows CI](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/49977466701), [job](https://github.com/Prajnanabodhini/Database_Discovery_Tool/actions/runs/49977466701/job/154050301839): 279 passed, 359 subtests. Independently 199-case local subset passed; full pytest unavailable locally. 248 tracked blobs verified and original v3.1.2 pack preserved. The prior report recorded 113 PASS after the v3.1.2 implementation; this audit superseded the freeze recommendation due to newly reproduced defects.

## Finding map

Paths under src/mssql_database_documenter; line numbers refer to audit SHA only.

| Finding | Priority | Reproducer / observed baseline result | Owner code | New prompt / acceptance |
|---|---|---|---|---|
| B-01 | P1 | View -> table computed expression -> local UDF -> external dependency allowed and enabled sample plan; missing USER_TABLE root fabricated/allowed | profiling/read_safety.py:117-129,233-261; profiling/stages.py:170-201; programmable_queries.py:106-124 | 03 / S01-S12 |
| B-02 | P1 | Unreviewed int profile value containing synthetic text survived export; independent audit passed | git_export.py:137-207,485-500; evidence_safety.py:196-233; publication_contract.py | 04 / P01-P14 |
| B-04 | P2 | Stage PASS, warning and object-level profile failure still AVAILABLE_COMPLETE | comparison/availability.py:100-147; fullrun.py:190-202; profiling/stages.py:362-450 | 05 / E01-E11 |
| B-03 | P2 | Two differently named DBs with complete observed structure produce NOT_COMPARABLE even for observed changed fields | reporting/stages.py:69-78; queries.py connection_identity; comparison/diff.py:41-52; comparison/engine.py:168-225 | 06 / C01-C14 |
| B-05 | P2 | Different quoted string contents produce equal normalized hash; status UNCHANGED with nonempty diff | lineage/static_sql.py:116-129; comparison/diff.py:41-52,142-154 | 07 / H01-H09 |

B-01 through B-05 are finding IDs, while B01-B12 without hyphen are baseline acceptance IDs. No unauthorized database access, actual disclosure or production incident was observed. All new reproductions were synthetic. B-05 may be inherited.

## Historic v3.1.2 acceptance linkage

| Previous finding | Historic criteria for targeted reconciliation (not blanket PASS) | v3.1.3 coverage |
|---|---|---|
| A-01 | S04/S07/S08; review S01-S10 and G01 | S01-S12, I01-I09, O02-O03, V gates |
| A-02 | P02/P05/P06/G04; review P01-P09 and G03 | P01-P14, I, O, U01-U05 |
| A-03 (protect) | P10-P15 | P, I, targeted tests, U |
| A-04 | C01/C03/C04/C05/C06/C07; V14/F05 real cross-school relevance | E/C/H, I, Q/U |
| A-05 (protect) | D01-D06 | P typed serializer, E metric compatibility, I/O |
| A-06 (protect) | L01-L05 | S/O/V |
| A-07 (protect) | R01-R08 | E/I/O/V/U |
| A-08 (protect) | X01-X06 | S/I/O/V |
| Final | F02/F04/F05/F08/F09 (plus other final gates) | F01-F10 and all mandatory current criteria |

Historical real evidence was reported by original repository report only: DB1 and DB2 metadata and metadata+logic coverage 20/20, safe-profile 20/20 with accepted contained view-binding warning, 4,882 checksums, four tested private derivatives, three regenerations, same-database two-run histories and three-run DB1 history. Do not claim they are independently verified current v3.1.3 live tests. Full-readonly not live exercised. This cycle requires independently approved and verified candidate live/actual cross-school evidence before freeze.
