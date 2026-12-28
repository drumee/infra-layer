# MAIL-07C-R — Production migration and reception

**Current verdict: `MAIL_07C_R_BLOCKED` for R6 closure, pending real scheduled backup and off-host-copy evidence.** The authorized R5B migration completed successfully on 28 December 2026 at approximately 14:11 UTC. The native guard accepts `oxymot-fr`, a new encrypted production export and its actual isolated restoration pass, and scheduled monitoring has recovered. This is not a failed migration, nor a production PASS: a manual backup/copy cannot qualify their timers.

## Exact accepted delivery and administrative gate

| Item | Accepted / executed reference |
|---|---|
| Source | `a387b41e478a0f193d8ca8393c55c93f47719a5d` |
| Isolated qualification | `78dde35` |
| Capsule SHA-256 | `e64257fc37fd7765a6207171a78d73ee8ca66c8af6d5f7ccfb16ca6cfff7a083` |
| Archive SHA-256 | `71d98b6f4e2e40270bf006668317e9f9377eeb14cd1d17b79c70d9daebefadc9` |
| Operation | `1f936944-59bf-45c1-b54d-d1a54dd22c1a` |
| Authorized transition | `vps-c5f4cd75` → `oxymot-fr` |
| Canonical plan SHA-256 | `5bb798e1396432815b81cbd13126e4850a18422419b6bd6cc7817523a56f91b5` |
| Saved plan file SHA-256 | `4a1a91d0f200fb4d9293d3e1bb19196a21c5f5d583cf79570543637ae46da823` |
| Machine binding SHA-256 | `3e09287068516e00a96576eba2c2bed7c56a0270492f9868804bfd908108b359` |
| Independent grant file SHA-256 | `eab86be698af3e25a960eda441f67d676136860f92d0d582810824d85d574f87` |
| Scoped preimage SHA-256 | `ac58f7392e92452def3879c4e02417d5752537808100597ddc4ea24ac7d96c43` |

The independently created descriptor was root-owned, mode 0400, single-link, at `production-preparation-20261228-01/work/administrative-approval.json` under the production artifact root below. The owner explicitly confirmed its real path/hash, replacing the earlier placeholders. The qualified authority reader verified exact scope, machine/plan/code/input/name binding and validity before execution. The grant was consumed once and its protected record is retained. The assistant did not issue or alter the grant. Its execution validity has since expired; do not renew or reuse it automatically.

Fresh preconditions included the complete frozen source inventory, stable machine/storage/provider corroboration, original authorization, exact system policy, real cloud-init merger inputs, NSS, rollback archive, secret-source fingerprints and all existing container identities. Machine ID/DMI/hostname remain corroboration, not standalone cryptographic attestation.

## Changes actually applied

The four-file release at `/opt/infra-host-identity/releases/a387b41e478a-e64257fc37fd` remains byte-identical to the accepted capsule. Its root transaction coordinator applied only the approved successor v1 authorization, configuration reference and two prepared authorization facets, static/effective hostname, owned cloud persistence drop-in and protected journal/consumption state.

- Static and effective hostname are both `oxymot-fr`.
- `/etc/cloud/cloud.cfg.d/99-drumee-host-identity.cfg` sets `preserve_hostname: true`. The **actual installed cloud-init merger**, including cached datasource and higher-priority inputs, reports preservation enabled. `manage_etc_hosts` remains `localhost`.
- `/etc/hosts`, public SMTP configuration, DNS/MX/PTR/EHLO, certificates/keys, accounts, registry generation and transport revision are preserved.
- The original protected authorization remains intact; a separate protected successor is consumed by the unchanged native guard. No authorization control is disabled or bypassed.
- All **58 SDK files** and **1,027 distributed producer files** still match the frozen references `f2d6f5dc2536f8a9c5079a64f4322d948443adf3` and `b59220b9bac5e2f0ea6e465c05b64c7446087f59`.
- The exact error-only backup wrapper patch was installed atomically with original owner/group/mode/xattrs retained. Original SHA-256: `0a89947ae8e51857911f45ac6507f79db37a5d236d59d0cabc2020e3cd7a9073`; installed SHA-256: `0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec`. Monitor bytes are unchanged.
- All **12 existing containers** retain IDs, images, StartedAt and running states; six mail roles are healthy. Queue count was zero before and after; spool/mailbox root identities are preserved. No queue flush/deletion was performed.
- Nine systemd configuration files, `/etc/hosts`, the original authorization and monitor wrapper are preserved as applicable in the 11-file preservation receipt. Existing backup/monitor/copy timers were not disabled, rescheduled or reset.

No VPS reboot, SMTP container restart/recreation, global upgrade, npm publication, PR merge, DNS/certificate/public identity change, Ghost/VPN/Somanos intervention or new account/key was performed. The pre-existing unrelated `oxymot-v2-pull.service` failure remains outside this remediation.

The first orchestration attempt correctly completed the qualified transaction and exact wrapper installation, then failed an **overly broad evidence assertion** that treated every Docker helper creation as a provider restart. Recorded Docker events show two short-lived probes of the known helper image, created/removed by the unchanged legacy preflight. Existing provider/neighbour containers had no lifecycle event and retained their identity/start times. The independent reception checked this explicitly. The migration was not reapplied, the grant was not reused, and the original failed harness log is retained. The executed initial wrapper remains in private evidence (SHA-256 `ab0ce84e76e789abbed38fc461782a113a770b5f2f589ef4d782c85f6cbd629e`); the versioned orchestration subsequently narrows this assertion to existing containers. Neither wrapper is the immutable four-file capsule.

## Production backup and isolated restoration

A separate R6 invocation of the existing backup service ran at **14:12:53–14:13:23 UTC**, exit 0. This was an explicit functional reception operation, not a lifecycle dependency of identity migration.

| Item | Result |
|---|---|
| Export | `20261228T141253Z-549df09d54b749f58bc47878c7ae3a66.gpg` |
| SHA-256 | `602c94b5c23c04ebeb073c46160204ebfca21ffced5300c1c11c3d05796eb51f` |
| Size | 24,530,163 bytes |
| Mailbox snapshots | 10 (current production inventory, not the historical three-box baseline) |
| Existing off-host pull service | Manual functional run succeeded at 14:15:17 UTC; pinned SSH identity/forced export path unchanged |
| Ciphertext off-host | Matching size and SHA-256 |
| Decryption / outer manifest | PASS, using existing authorized testbox custodian keyring; no private key export |
| Inner integrity | All 10 snapshots and 359 recorded files verified |
| Actual selective restore | Dovecot dsync restored one selected mailbox in disconnected owned VM |
| Comparison | 44 messages; folders, message bytes, flags and nanosecond internal dates match |
| Sealed snapshot metadata | File hashes, owners, modes and recorded message mtimes match |

Restoration uses only the newly copied ciphertext. No live production mailbox or authorization was restored. The Dovecot restore container uses network `none`, no published port, read-only root, UID/GID 5000, dropped capabilities, bounded memory/CPU/PIDs and only the owned restore directory. Production configuration/plaintext was not deployed in the VM. All existing VM containers were preserved.

Early restore-harness attempts exposed missing writable temporary storage and Dovecot CLI/environment requirements. They are retained as failures; the final successful run explicitly supplies `/tmp`/`/run` tmpfs, `--no-userdb-lookup` and `USER`, without changing production or candidate bytes. Restoration proof is the successful `selective-restore.json`, not those failed attempts or the historical MAIL-07C restoration.

All ten pre-existing encrypted production exports were hash/size-verified unchanged. No historical backup or failure evidence was deleted. Scheduled monitoring returned `critical=[]`, `warnings=[]`, `pilot_only_stop=false` at **14:13:55 UTC** and subsequent timer observations. Previously recorded stale-backup/export warnings remain available.

## External public reception

From testbox at **14:14:17 UTC**:

| Interface | Observation |
|---|---|
| `https://oxymot.fr/` | HTTP 200, normal final URL |
| SMTP submission 587 | EHLO 250, STARTTLS 220, TLS 1.3, trusted certificate/hostname; EHLO still `mail.oxymot.fr` |
| IMAPS 993 | Trusted TLS 1.3 and unauthenticated NOOP OK |
| Certificate DER SHA-256 | `89c5fc44a59f2ef9344a6c2620d1700e2be86bd12a0fddc403b6643477a905ad`, unchanged |
| PTR | `mail.oxymot.fr`, unchanged |
| AUTH / email submission | None performed by the observer |

Public A/AAAA/MX/TXT/DMARC and actual existing DKIM selector answers match before/after (order-independent comparison in the exported receipt). No public DNS, certificate or SMTP identity was changed. The post-reception source/secret-source checks cover both existing DKIM keys and TLS sources.

## R6 matrix — distinguish production observations from isolated tests

`PASS (isolated)` means the accepted candidate's deliberate fault/concurrency/rollback test, not destructive production testing. A test remains pending where actual production scheduling is required.

| ID | Status | Evidence / limit |
|---|---|---|
| T01 HTTP | PASS production | External HTTP 200 after migration |
| T02 SMTP | PASS production | Validated EHLO/STARTTLS after migration |
| T03 IMAPS | PASS production | Validated TLS/NOOP after migration |
| T04 Postfix | PASS production | Existing ID/image/start unchanged, healthy |
| T05 Dovecot | PASS production | Same; actual native backup succeeds |
| T06 OpenDKIM | PASS production | Same; both key sources unchanged |
| T07 Identities | PASS production | Registry, native sources, PTR/EHLO/TLS and secret fingerprints preserved |
| T08 Queues | PASS production | Zero before/after, spool storage identity preserved; no queue operation |
| T09 Backup | PASS production | Real existing service exit 0; new 10-mailbox ciphertext |
| T10 Monitor | PASS production | Nominal scheduled execution after fresh backup |
| T11 Backup timer | **PENDING** | Last trigger still 28 December 01:15 UTC; next actual trigger 29 December 01:15 UTC |
| T12 Monitor timer | PASS production | Raw D-Bus trigger/start timestamps after migration; exit 0 and nominal report |
| T13 Dependencies | PASS scoped | Existing units/drop-in unchanged; before/after graph retained; no added provider/consumer edge |
| T14 Locks | PASS isolated + production observation | Qualified fault/contention tests; actual transaction/native backup finish; no production fault injection |
| T15 Concurrency | PASS isolated | Qualified bounded contention/backup/monitor scenarios; production timer remains enabled; no claim of forced production overlap |
| T16 Encryption | PASS production | New GPG output and receipt; existing recipient reused |
| T17 Integrity | PASS production/off-host | Ciphertext, outer manifest, 10 snapshots, 359 files |
| T18 Restore | PASS isolated using new production data | Real dsync restore from off-host ciphertext, 44 messages matched |
| T19 History | PASS production | Ten historical ciphertexts hash/size unchanged |
| T20 Off-host copy | **Functional PASS; timer PENDING** | Existing service copied new ciphertext; actual post-migration scheduled invocation still required |
| T21 Consumer independence | PASS scoped | No Oxy-form/Ghost lifecycle called; backup/restore are separate provider-owned reception operations |
| T22 OX-LC-01 | PASS applicable scope | Own metadata recovery, no support lifecycle transfer; no global platform conformity claim |
| T23 Neighbours | PASS production | All 12 existing container IDs/images/start/running preserved; unrelated pre-existing failure retained |
| T24 Alerts | PASS scoped | Unchanged monitor/alert configuration; actual stale warnings retained and scheduled nominal recovery observed; fault injection qualified only in isolation |
| T25 Rollback | PASS isolated + production recoverability | Exact scoped preimage and completed journal/successor/consumption recovery capsule verified off-host; production rollback not executed |

## Scheduled evidence collection and resumption

The original backup timer remains daily **01:15 UTC**. The original off-host pull remains hourly. A manual success is deliberately not relabelled as a timer success. Read-only one-shot collectors are registered independently:

| Host | Transient observer | Observation time |
|---|---|---|
| Oxymot | `mail07cr-reception-observer-20261229.timer` | 29 December 02:10 UTC / 03:10 CET |
| testbox | `mail07cr-offhost-observer-20261229.timer` | 29 December 02:12 UTC / 03:12 CET |

They execute the versioned timer observer through the canonical artifact runner, write evidence, and never start/stop/alter a mail or copy job. They are one-shot collectors, not new service dependencies. They verify raw realtime/monotonic timer and service timestamps, result/status, timer state and off-host ciphertext integrity. They cannot close the report or notify the author automatically. Their output must be reviewed before a final verdict. A transient collector is not guaranteed to survive an unexpected host reboot; no reboot is scheduled.

After 29 December 02:12 UTC, inspect new `evidence/timer-observation-*.json` and corresponding journals on both hosts. Require successful real backup, monitor and pull triggers after migration, and correlate the scheduled export to off-host receipt/hash. Retain all pending observations and failures. Re-run read-only reception/HTTP/TLS/source checks, update this matrix, verify canonical artifacts, then commit the final reception. Do not rerun `apply`, consume another grant, advance timers, reset failures or infer success merely from an enabled timer. Any changed identity/source/policy or new service failure requires investigation.

## Persistence and rollback

**No production reboot was authorized or performed.** Actual static/effective names and merged cloud policy agree; production reboot persistence remains unobserved. The accepted laboratory candidate survived real reboots, including interruption between hostname and authorization metadata. A production reboot would require a separately approved maintenance window, neighbour/queue inventory and before/after external checks. Do not relabel laboratory reboot evidence as production evidence.

The original authorization, exact scoped preimage and transaction/grant/consumption history remain protected on the VPS and in a separately encrypted off-host migration recovery capsule. Recovery ciphertext SHA-256: `b1ba29229dbca05d96e0cb464d81ea003de6a51221802ecb18e51922bbacba03` (145,136 bytes). Off-host decryption checks the exact plan/grant/preimage, completed journal, consumed record and every successor file; no configuration is deployed by that verification.

Preferred compatible-code rollback retains the valid successor and persistent `oxymot-fr` identity, and can restore only the original wrapper if separately authorized. Full identity/system rollback requires a **new independently issued exact-current-journal rollback grant** and the accepted coordinator. It restores the scoped original bytes/attributes and initial effective name without mailbox restoration/container restart. Because the initial effective name was already `oxymot-fr` with old authorization/static settings, full rollback deliberately returns native host refusal; it is not nominal operation. Never edit/delete the ledger, barrier or protected authorization manually. See [the production runbook](host-identity-production-runbook.md).

## Evidence custody and Git

Authoritative production runs:

```text
/root/artifacts/infra-layer/MAIL-07C-R/production-preparation-20261228-01/
/root/artifacts/infra-layer/MAIL-07C-R/production-execution-20261228-01/
/var/lib/drumee-host-identity/
```

External/restore evidence:

```text
testbox:/home/somanos/artifacts/infra-layer/MAIL-07C-R/production-observer-20261228-01/
testbox VM mail07cr-identity-vm:/root/artifacts/infra-layer/MAIL-07C-R/production-restore-20261228-01/
```

The VM evidence is mirrored onto testbox. Production/observer runs remain pinned/resumable with qualification/backup protections; the completed restore run is pinned. Canonical artifact tool SHA-256 remains `9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`. Private grants/plans/journals, keys/messages, raw logs and recovery bundles are excluded from Git. Cleanup remains preview-first; no required data is eligible for deletion.

Key receipts: production `qualified-apply.stdout`, `production-reception.json`, `preservation.json`, `migration-recovery-receipt.json`, `post-journal-*.stdout`, timer observations; testbox `post-migration.json`, `production-backup-integrity-and-restore.json`, `migration-recovery-offhost.json`, `production-restore-guest-evidence.tar.gz` and timer observations. Failed orchestration/restoration attempts remain in canonical command logs.

Expurgated machine-generated receipts are versioned as [production R5B reception](evidence/production-r5b-reception.json) and [external/integrity/restore reception](evidence/production-r6-external-and-restore.json). Their pending timer observations are deliberately retained.

Git delivery stays on `fix/mail-07c-r-diagnosis`, PR [#50](https://github.com/drumee/infra-layer/pull/50) **draft**. The production capsule is still the accepted source commit, not the later operational evidence/documentation commits. No merge, registry publication or platform migration is included.
