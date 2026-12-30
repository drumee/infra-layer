# MAIL-07C-R — Qualification status at the R4 approval gate

Final production phase: [closed R6 reception](MAIL-07C-R-Production-Qualification.md), **`MAIL_07C_R_PRODUCTION_PASS_WITH_RESERVATIONS`**. The previously missing real scheduled backup/off-host-copy evidence now passes. Actual isolated restoration and preservation receipts retain their original scope; no full production VPS reboot is claimed. The accepted capsule remains unchanged. The R4 matrix below is historical; the linked R6 matrix is authoritative for closure.

> Historical R4 checkpoint/design below, preserved for traceability. The owner subsequently approved isolated development and qualification. The delivered candidate is now qualified **only in isolation**; see [the exact candidate reception](MAIL-07C-R-Host-Identity-Migration-Qualification.md) and [current operating contract](host-identity-operations.md). No production installation is authorized. The final candidate preserves `/etc/hosts` and validates existing NSS resolution, instead of adding an alias that cloud user-data could overwrite.

## Historical pre-implementation record

**Revision 2:** the owner accepted the diagnosis and rejected restoring the old hostname. The new [host-migration test plan](hostname-migration-test-plan.md) adds legitimate/foreign-host admission, protected authorization, legacy compatibility, persistence and rollback tests. They are planned, not passed. A review-only backup error patch has ten isolated testbox tests passing; nothing is installed in production.

**`MAIL_07C_R_DIAGNOSIS_COMPLETE`, not a production PASS.** Diagnosis and read-only guard counterfactual are complete. No production remediation, new backup, restore or concurrency fault injection has been executed in this lot. MAIL-07C's historical restoration is retained as a reference and is not relabelled as a new R6 result.

| ID | Pre-remediation evidence / required post-approval qualification |
|---|---|
| T01 Site availability | PASS diagnosis: oxymot.fr HTTP 200; repeat after intervention |
| T02 SMTP availability | PASS diagnosis: EHLO 250, STARTTLS 220, TLS 1.3 trusted; no AUTH/DATA; repeat |
| T03 IMAPS availability | PASS diagnosis: trusted TLS 1.3 and unauthenticated NOOP OK; repeat |
| T04 Postfix preserved | Runtime identity baseline recorded; compare ID/StartedAt/image and queue after intervention |
| T05 Dovecot preserved | Same requirement; no restart proposed |
| T06 OpenDKIM preserved | Same requirement; no key/config change proposed |
| T07 SMTP identities | No mutation performed; fingerprint/generation comparison required after intervention |
| T08 Queues preserved | Queue count and spool root identity captured; retain messages, no flush/delete |
| T09 Backup nominal | FAIL before remediation; native host-guard refusal reproduced; successful real run pending approval |
| T10 Monitor nominal | FAIL/active alert before remediation; stale backup/export warnings; nominal run pending actual backup |
| T11 Backup timer | Actual daily failed triggers proven; a successful scheduled run is still required |
| T12 Monitor timer | Actual repeated triggers proven; a nominal scheduled result is still required |
| T13 No dependency cycle | Focused seven-unit ordering graph acyclic; no consumer lifecycle edge found; retain graph |
| T14 No deadlock | Current cause is not deadlock; static lock-order analysis done; isolated contention test pending |
| T15 Controlled concurrency | Not executed; isolated backup/monitor contention and bounded timeout tests required |
| T16 New encrypted backup | Not executed; post-approval ciphertext and complete receipt required |
| T17 New backup integrity | Not executed; verify ciphertext, manifest and inner payloads privately |
| T18 Actual isolated restore | Not executed in this lot; mandatory after new off-host backup |
| T19 Historical backups | No deletion or mutation performed; inventory/hash preservation check required |
| T20 Off-host copy | MAIL-07C historical proof retained; current successful source/copy timer results still to verify |
| T21 Independence from Oxy-form | No consumer lifecycle dependency in examined scripts/units; isolated unavailable-consumer test pending |
| T22 OX-LC-01 conformity | Task-requirement matrix supplied; wider platform limitations and missing standalone specification noted |
| T23 Neighbouring services | No service mutation performed; fresh baseline and before/after checks required |
| T24 Monitoring and alerts | Stale alerts observed, not masked; isolated warning/critical cases and nominal scheduled recovery pending |
| T25 Rollback | Exact one-attribute rollback described; isolated rehearsal and resulting host-guard refusal to record |

## Accepted diagnostic receipts

- `evidence/guard-probe.json`: installed native guard as real service UID; current refusal and process-local hostname-only success.
- `evidence/host-binding.json`: matching machine/Docker/storage/receipt digest; only hostname mismatch exported.
- `evidence/chronology.json`: first retained daily failures after last successful export and script SHA-256 values.
- `evidence/comparison-and-units.json`: 1,027 Debian + 58 payload files unchanged, unit relationships and timer state.
- `evidence/runtime.json`: mail role identities, health, queue count, spool/mailbox root identities and active units.
- `evidence/protocol-readiness.json`: HTTP, SMTP and IMAPS readiness without authentication or message submission.

Raw logs, unit snapshots, intermediate diagnostic failures and metadata stay private on oxymot.fr at `/root/artifacts/infra-layer/MAIL-07C-R/diagnosis-20261228/`. The canonical artifact manifest is pinned and resumable for the approval gate. Default cleanup is preview-only through the unchanged canonical `artifacts-cleanup`; no evidence is eligible for deletion while required/pinned. No cleanup deletion is performed by this lot.

Original reference: `/home/somanos/artifacts/infra-layer/MAIL-07C/production-20261208/`, including `close-installed-integrity.json`, `final-backup-integrity.json`, `offhost-restore-integrity.json`, `close-backup-automation.json`, the frozen source locks and closure dossier. The new isolated R6 execution must retain its own canonical execution artifacts and not overwrite that reference.
