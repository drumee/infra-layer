# MAIL-07C-R — Diagnosis

**Owner decision, 28 December 2026:** diagnosis validated; the original remediation was rejected. The rename to `oxymot-fr` is deliberate and must be retained. The fault is the absence of an authorized host-identity migration, not an unwanted hostname change. The [revised R4 plan](MAIL-07C-R-Remediation-Plan.md) supersedes the earlier restoration proposal. No production remediation has been performed.

**Verdict: `MAIL_07C_R_DIAGNOSIS_COMPLETE`. Production remediation has not been authorized or applied.** Scope completed: R1–R4, with the reference limitations recorded below. This verdict is not a production recovery PASS.

## Root cause and consequence

The running host has transient hostname **`oxymot-fr`**, while both `/etc/hostname` and the qualified professional activation receipt specify **`vps-c5f4cd75`**. The native `professional.host` guard compares `os.hostname()` with that receipt. It currently refuses professional maintenance with **`MAIL_PROFESSIONAL_HOST_MISMATCH`**.

This refusal occurs before mailbox copying, metadata creation and encryption. The production wrapper discards the child's error details and raises `RuntimeError: backup command failed: node`. Its failure is real; it is not evidence that Node itself is broken.

The monitor separately reports `BACKUP_OLDER_THAN26H` and `SEALED_PRODUCTION_EXPORT_OLDER_THAN26H`, with `critical=[]` and `pilot_only_stop=false`. Its nonzero exit is an expected alert for the missing fresh backups. The two failed units therefore have a common causal chain: host identity drift → backup refusal → stale-backup alerts. No monitor failure needs to be hidden or reset to address the incident.

The machine ID, Docker version **29.9.2**, approval digest and storage device/inode still match the qualified receipt. An invocation of the installed guard as **UID 1000**, the backup service's identity, reproduces the hostname refusal. A second invocation changes only `os.hostname()` inside that short-lived diagnostic process: the same guard returns **OK**. The kernel hostname, files and services were unchanged. This establishes the host-binding defect, not successful execution of the complete backup pipeline.

## Evidence and timeline

| Time, UTC | Evidence |
|---|---|
| 2026-12-08 | MAIL-07C: encrypted backup of three mailboxes, integrity verification, off-host copy and selective restore qualified |
| 2026-12-16 01:15:30 | Last completed encrypted export observed; it covers the then-current inventory of ten mailbox entries |
| 2026-12-17 01:15:06–07 | First scheduled failure after that last success; wrapper reaches `backup-mailbox` and fails in about 1.4 seconds |
| 2026-12-17 03:16:11 | First retained monitor sample with both stale-backup warnings, consistent with the 26-hour threshold |
| 2026-12-27 01:15:17 | Latest scheduled backup failure before this diagnosis |
| Current diagnosis | Monitor still repeats its stale-backup alerts; the native host guard still refuses the current transient hostname |

The retained hostnamed journal does not identify who changed the transient hostname or the exact change time. `/etc/hostname` was not renamed. The host has not rebooted since 2026-12-07. The evidence supports a change between the last successful and first failed scheduled maintenance, but does not attribute an actor or a specific command. Historical wrapper logs did not retain the native refusal code; the current code is reproduced directly by the read-only guard probe.

## Comparison with MAIL-07C

| Item | Reference | Current result |
|---|---|---|
| Debian distribution | `b59220b9bac5e2f0ea6e465c05b64c7446087f59` | **1,027 files checked, zero mismatches** |
| Infra payload | `f2d6f5dc2536f8a9c5079a64f4322d948443adf3`, `0.1.0-alpha.7-mail07c.5` | **58 files checked, zero mismatches** |
| Backup wrapper | MAIL-07C closure dossier | Identical SHA-256 `0a89947ae8e51857911f45ac6507f79db37a5d236d59d0cabc2020e3cd7a9073` |
| Monitor wrapper | Same dossier | Identical SHA-256 `87f32a4b10a972995daa50371323b1c4b2269bdecac2a5560ec797a1f5a9dbfb` |
| Qualified activation hostname | `vps-c5f4cd75` | Receipt unchanged; transient OS hostname diverges |
| Static OS hostname | `vps-c5f4cd75` | Still `vps-c5f4cd75` |
| Docker binding | 29.9.2 | Matches |
| Machine/storage binding | Qualified IDs | Match; identifiers themselves are not exported |
| Mailbox inventory | Three at initial acceptance | Ten entries backed up by the last successful daily run; preserve the current inventory, do not delete or reduce it to three |
| Local timer | 02:15 Europe/Paris, persistent | Still enabled and firing; job fails |
| Monitor timer | OnBootSec=3min, OnUnitActiveSec=60s | Still firing; repeated warnings are active, not merely a historical failed state |

The initial source comparison used an incorrect assumption about an archive directory prefix. That comparison is retained privately as invalid and superseded; the corrected comparison uses the archive's actual unprefixed 1,027 paths. Likewise, an initial guard probe executed as root hit an ownership check in its counterfactual. The accepted guard proof uses the real service UID 1000. Neither preliminary diagnostic attempt changed production configuration.

## Versions, qualification, publication and deployment are separate

The MAIL-07C source-lock explicitly records acquisition as **`local-unpublished-archive`**. The retained `.tgz` is an immutable delivery artifact, not proof of npm registry publication. That exact payload is deployed and now verified by file hashes. The original selective restore remains a historical qualification result, not a new successful recovery on 28 December.

At inspection, Infra Layer PR #45 is open and unmerged, head `6fa30c61a486e294e4ec7abbe1da0e5b8d3c771d`; Debian PR #20 is open and unmerged, head `b87a10eedffb2e80f82175d5aed3dff6bbc95360`. Those source/documentation heads must not be substituted for the frozen runtime payload and distribution revisions above. These source and merge facts do not authorize a migration. The old name-restoration proposal was rejected; the revised native transition needs its own implementation, qualification and exact frozen maintenance capsule.

## Systemd and script analysis

The real selected dependency graph and lock order are in [dependencies.md](dependencies.md); machine-readable selected properties are in `evidence/comparison-and-units.json`. Raw unit definitions, all properties and dot output are retained privately. The backup and monitor have `After=infra-mail-pilot.service`, not application consumer dependencies. Neither has a `Requires`, `Wants`, `BindsTo` or `PartOf` relationship to Oxy-form. Backup OnFailure activates only the mail backup alert unit. No cycle was detected in the focused seven-unit ordering graph. Both timers have actually triggered their jobs.

The backup holds its independent export `production-backup.lock`, then invokes the administrative reader or maintenance wrapper. Maintenance takes the mail administrative lock (15-second bounded acquisition), then uses a distinct nonblocking transport lock in the native API. The final configuration export takes the administrative lock with a 30-second bound. The monitor takes none of those locks. There is no recursive backup invocation or observed reverse lock acquisition in these paths. The current failure occurs at host identity validation, before the transport backup operation, and its duration is inconsistent with the proposed 15/30-second lock-wait explanation. Controlled contention tests remain part of R6; no production lock was deliberately held.

The SMTP backup optionally captures mail-integration metadata under Oxy-form's operator-state `mail07c` directory when it exists. That is a cross-owner metadata inclusion to review separately, but absence is explicitly tolerated and no application backup, restore, restart or image replacement is called. It is not the observed failure.

## OX-LC-01 assessment

The historical Oxy-form failure is a different path: its generic application image transition requires `VERIFIED_BACKUP_REQUIRED`, while the composed mail profile refuses generic recovery as `SMTP_RECOVERY_UNQUALIFIED`; generic image rollback also refuses `INCOMPATIBLE_ROLLBACK`. The observed standalone mailbox backup invokes neither generic application image activation nor that backup-evidence validator.

References examined: Oxymot's `SEM-CONV-06R-DEPLOYMENT-BLOCKER.md`, `SEM-CONV-06R-ROLLBACK.md`, and Ox-OS `OX-05A-kernel-contracts.md` §8. The inspected Ox-OS Infra checkout `b98a7db60610f2166df5ec542b75c2a693a62565` retains global activation semantics; its distribution checkout is `ca52b83f7bcb807198051dcfa5157764584f3ed7`. The positive application-only transition witness is described as future qualification, not an accepted production deployment. No compatible, independently qualified OX-LC-01 correction is evidenced as deployed on this SMTP instance.

The standalone OX-LC-01 specification with canonical LC-01–LC-10 numbering was not found in the examined files. Its location has been requested. [The conformity matrix](ox-lc-01-conformity.md) maps the ten explicit requirements in this task and labels broader application-lifecycle limits; it does not invent an unavailable specification or qualify the entire platform.

## Classification

| Candidate explanation | Finding |
|---|---|
| Regression since MAIL-07C | **Yes: runtime host identity drift**, with identical qualified code and wrappers |
| Same root cause as Oxy-form/OX-LC-01 | **No** for the current two failed units; the generic lifecycle defect remains separate |
| Circular systemd dependency | Not found in the focused graph; real timers continue to trigger |
| Lock conflict/deadlock | Not the reproduced cause; no evidence of recursion or reverse lock order in the examined paths |
| Scheduling defect | No: scheduled jobs run and fail; monitor alerts correctly |
| Configuration error | **Intentional runtime rename without a corresponding supported authorization migration** |
| Qualified correction missing from deployment | No drift in the 1,085 frozen source files; no corrective package installation proposed |

## Preserved production and evidence

SMTP STARTTLS and IMAPS TLS 1.3 handshakes validate successfully; EHLO and unauthenticated IMAP NOOP succeed. oxymot.fr returns HTTP 200. No SMTP AUTH, message submission, mailbox read, password reset or Ghost operation was performed. Mail role identities and queue count are recorded for later comparison. No timers were disabled, failed states reset, hostname changed, service restarted or queue altered.

Canonical private execution evidence on **oxymot.fr**, root-owned:

`/root/artifacts/infra-layer/MAIL-07C-R/diagnosis-20261228/`

The canonical artifact tool from the frozen source is pinned by SHA-256 `9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`. The local artifact initializer refused its filesystem as `ARTIFACT_STORAGE_NOT_PERSISTENT_WRITABLE`; no weakened retention implementation was substituted. Production-side evidence uses the canonical store on persistent storage; only redacted receipts and source are committed here. No historical MAIL-07C evidence was deleted or altered.
