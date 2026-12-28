# Host-identity migration qualification plan

> Historical R4 checkpoint/design below, preserved for traceability. The owner subsequently approved isolated development and qualification. The delivered candidate is now qualified **only in isolation**; see [the exact candidate reception](MAIL-07C-R-Host-Identity-Migration-Qualification.md) and [current operating contract](host-identity-operations.md). No production installation is authorized. The final candidate preserves `/etc/hosts` and validates existing NSS resolution, instead of adding an alias that cloud user-data could overwrite.

## Historical pre-implementation record

**Planned tests, not executed migration results.** Only the existing diagnosis and the ten isolated error-propagation proposal tests have been run. A new host-migration capability must be implemented and qualified before a production installation decision.

Use a dedicated VM/project on testbox, pinned legacy source/SDK, disposable service identities, controlled data and its own canonical private artifact run. Never simulate hostname drift, lock contention, partial writes, foreign identities or reboots on production. Do not invoke application lifecycle or submit external emails as part of this qualification.

| ID | Scenario and required result |
|---|---|
| H01 | Legacy qualified hostname with original receipt remains accepted without a migration |
| H02 | Renamed legitimate host with old receipt still gets `MAIL_PROFESSIONAL_HOST_MISMATCH` before authorization |
| H03 | Approved successor on the same legitimate VPS is accepted by the **unchanged legacy guard** |
| H04 | Same new hostname, different machine ID: refuse before any write |
| H05 | Changed root path/device/inode/filesystem/owner or read-only mount: refuse |
| H06 | Changed provider instance, DMI identity or filesystem UUID anchor: refuse; absence is not silently treated as a match |
| H07 | Wrong deployment, transport revision/digest, receipt/config/prepared hash: refuse |
| H08 | Missing, self-issued, writable, wrong-owner, symlink, multi-link or write-capable approval descriptor: refuse |
| H09 | Expired/replayed/different-request authority: refuse unauthorized transition; completed same-request replay is deterministic |
| H10 | No `force`, acceptance mode, hostname-ignore option or machine-ID-only auto-admission path exists |
| H11 | New receipt changes only hostname and approval UUID; old receipt bytes/hash remain intact |
| H12 | Normal legacy source verification still checks all 58 members; active source lock/cache are unchanged |
| H13 | SMTP public hostname, EHLO, PTR/DNS, certificates, keys, accounts/grants and registry generation unchanged |
| H14 | Running container IDs/StartedAt/image IDs, queues and storage identities unchanged through migration |
| H15 | Crash before/after each staged metadata replacement: no unauthorized mixed-state admission; same-request reconcile works |
| H16 | Duplicate/parallel migration and native admin/backup attempts: bounded locks, no deadlock or silent second transition |
| H17 | Foreign/stale reconciliation request cannot overwrite changed state or remove another operation's barrier |
| H18 | Legacy preflight, backup and TLS-maintenance readers consume the successor correctly; no partially migrated entrypoint |
| H19 | Static and transient names both `oxymot-fr` after the approved persistence phase |
| H20 | Isolated reboot with cached old provider hostname keeps `oxymot-fr`; effective preserve_hostname is true |
| H21 | Isolated DHCP/cloud-init reassertion and local resolution cases preserve intended name without disabling other cloud-init modules |
| H22 | Interruption between authorization and host persistence is detected/reconciled; no premature completion claim |
| H23 | Actual backup succeeds with the successor using the frozen data-plane stack and current inventory |
| H24 | Monitor returns nominal only after fresh snapshots and sealed export; stale/critical alert behaviour remains intact |
| H25 | Actual timer-triggered backup and monitor executions succeed; manual starts alone are insufficient |
| H26 | New ciphertext integrity, existing off-host copy and actual isolated selective restore compare bytes/flags/dates/permissions privately |
| H27 | Oxy-form unavailable in the lab does not prevent provider identity maintenance; no consumer lifecycle calls |
| H28 | Spies plus real Docker events show zero provider restart/recreation/image changes, zero application backup/restore during migration |
| H29 | Compatible-code rollback retains new-host admission with the valid v1 successor and legacy guard |
| H30 | Explicit authorization rollback while retaining `oxymot-fr` safely restores refusal, without altering messages or hiding failure |
| H31 | New capability package/launcher provenance, locked manifest and no publication/registry fallback verified |
| H32 | Neighbouring services, historical backups, independent timers and alert units remain preserved |

Production R5 is limited to the exact candidate and scoped metadata/host configuration approved after those results. Production observation must separately record normal scheduled jobs, backup/export/copy and isolated restoration receipts. A real production reboot is not implicitly authorized; record any remaining production-reboot observation limit honestly.

## Already executed, separate evidence

The proposed backup failure-path patch was tested on testbox using the actual proposed function AST without executing module-level backup actions. Ten tests passed: legitimate native-code propagation, no synthetic secret/address leakage, malformed/oversized/non-UTF8 input, unknown code/type/shape rejection, native-vs-other-command distinction and unchanged success bytes. These tests qualify only that proposal's isolated failure/success handling, not the migration or a production backup.
