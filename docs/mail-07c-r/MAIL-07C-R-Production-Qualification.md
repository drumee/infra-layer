# MAIL-07C-R — Production preparation and reception status

**Verdict: `MAIL_07C_R_BLOCKED` at the mandatory independent administrative approval gate.** R5A technical preparation passes. The exact production plan is ready for independent reception; no technical preflight blocker was found. R5B has not been applied and production R6 is not closed. A preparation approval is not a migration grant, and no grant was auto-issued.

## Accepted candidate and exact plan

The owner accepted source `a387b41e478a0f193d8ca8393c55c93f47719a5d`, qualification `78dde35`, capsule SHA-256 `e64257fc37fd7765a6207171a78d73ee8ca66c8af6d5f7ccfb16ca6cfff7a083`, archive SHA-256 `71d98b6f4e2e40270bf006668317e9f9377eeb14cd1d17b79c70d9daebefadc9`. Only those bytes are staged. No other candidate, global Infra Layer/Ox-OS upgrade, npm publication, merge, VPN or Ghost activity is included.

| Production reception item | Exact value |
|---|---|
| Operation UUID | `1f936944-59bf-45c1-b54d-d1a54dd22c1a` |
| Old authorized / intended name | `vps-c5f4cd75` / `oxymot-fr` |
| Initial effective name | `oxymot-fr` |
| Canonical plan hash (authorization field) | `5bb798e1396432815b81cbd13126e4850a18422419b6bd6cc7817523a56f91b5` |
| Saved plan file hash | `4a1a91d0f200fb4d9293d3e1bb19196a21c5f5d583cf79570543637ae46da823` |
| Binding hash | `3e09287068516e00a96576eba2c2bed7c56a0270492f9868804bfd908108b359` |
| Scoped preimage hash | `ac58f7392e92452def3879c4e02417d5752537808100597ddc4ea24ac7d96c43` |
| Private review bundle hash | `d3237c215a3dccc73aa97fd1d350633b6df0f9d14787b6df5e946a23aff9175b` |

The full sensitive plan is retained privately on the VPS at:

```text
/root/artifacts/infra-layer/MAIL-07C-R/production-preparation-20261228-01/production-plan.json
```

[Independent administrative reception](MAIL-07C-R5A-Administrative-Reception.md) supplies the exact review request, protected locations, non-executable schema illustration and next gate. The administrative descriptor must be independently issued, root-owned mode 0400 and single-link, bound to this exact operation/plan/code/binding/names and a bounded validity period. The assistant has not created it. The canonical plan hash differs from `sha256sum` of the saved JSON file; do not interchange them.

## R5A observations on the actual VPS

Read-only preflight at `2026-12-28T13:35:06Z`, sealed preservation check at `2026-12-28T13:45:56Z`:

- The original machine ID, Docker version and root device/inode still match the original protected authorization. Provider-instance/DMI and filesystem UUID corroboration match the accepted diagnosis. These identifiers remain corroboration, not standalone cryptographic attestation.
- All **58 SDK files** and **1,027 distributed producer files** match the frozen SDK `f2d6f5dc2536f8a9c5079a64f4322d948443adf3` / distribution `b59220b9bac5e2f0ea6e465c05b64c7446087f59`. The SDK inventory has no extra members. No guard/cache/source-lock was modified.
- The effective name is already `oxymot-fr`; the static name is still `vps-c5f4cd75`. Existing NSS resolves `oxymot-fr`. `/etc/hosts` stays unchanged.
- The installed cloud-init merger was inspected and used **only for read-only/shadow configuration analysis**. Cached OpenStack datasource, user/vendor data, kernel/runtime/base configuration and service-supplied overrides were considered. Current effective `preserve_hostname` is false; the exact proposed drop-in makes it true. `manage_etc_hosts` remains `localhost`; no module, metadata fetch, cache cleanup or live cloud configuration change was performed. No conflicting higher-priority override was found. Configuration input hashes remained unchanged.
- Six mail roles are running and healthy. All **12 existing containers**, including neighbours, retain their IDs/images/StartedAt/running states through preparation. Queue count is zero. Storage identities, public registry and TLS/key-source fingerprints are retained and unchanged.
- The backup wrapper is still original SHA-256 `0a89947ae8e51857911f45ac6507f79db37a5d236d59d0cabc2020e3cd7a9073`; the monitor is unchanged SHA-256 `87f32a4b10a972995daa50371323b1c4b2269bdecac2a5560ec797a1f5a9dbfb`. The accepted patch output `0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec` was generated privately but **not installed or run**.
- The unchanged native preflight, executed as real deployment UID 1000, still returns the expected `MAIL_PROFESSIONAL_HOST_MISMATCH`. No hostname spoofing, ignored comparison, acceptance mode or guard bypass was used.
- Existing backup/monitor failures and their journal evidence are preserved; timers have not been disabled, rescheduled, manually triggered or reset. `oxymot-v2-pull.service` was already failed in the initial inventory and remains outside this remediation.
- Ten historical encrypted exports were inventoried without alteration/deletion. No new mailbox/provider backup was initiated by preparation.

### External baseline from testbox

At `2026-12-28T13:38:56Z`, outside the VPS:

| Check | Result |
|---|---|
| HTTPS `https://oxymot.fr/` | HTTP 200, normal final URL |
| SMTP EHLO | 250; public identity `mail.oxymot.fr` |
| STARTTLS | 220, TLS 1.3, normal trust and hostname validation |
| EHLO after TLS | 250 |
| IMAPS | TLS 1.3, validated certificate, unauthenticated NOOP OK |
| Certificate fingerprint | `89c5fc44a59f2ef9344a6c2620d1700e2be86bd12a0fddc403b6643477a905ad` (DER SHA-256) |
| PTR | `mail.oxymot.fr` |
| DNS | Public A/AAAA/MX/TXT/DMARC and actual existing DKIM selectors captured as baseline |
| Emails / AUTH attempts | **0 / 0** |

Public service identities remain separate from OS naming. DNS, MX, PTR, EHLO, certificates, keys and accounts were not modified. These observations are a baseline, not a post-migration success claim.

## Preparation-only server changes and rollback material

New staged code:

```text
/opt/infra-host-identity/releases/a387b41e478a-e64257fc37fd/
```

Manifest/member hashes and the exact four-file capsule are verified. Code directories are root-owned 0755, files 0644 and non-writable by the deployment user; the read-only legacy reader can traverse them. The initial staging helper inherited a private umask and its first deployment-UID reader could not access the new code directory. That preparation failure is preserved; only the newly staged code directory modes were corrected, with all accepted bytes reverified. No active service or authorization was changed.

The new `/var/lib/drumee-host-identity` directory is root-owned 0700, empty, on verified writable persistent ext4 with adequate space/inodes. A dedicated write/fsync/readback probe succeeded and its owned temporary probe was removed. No migration journal, reservation, consumed grant or successor receipt exists.

The root-owned 0400 production profile is retained under the private run's `work/` directory, with a sealed private 0600 snapshot in evidence. The plan is private 0600. The scoped rollback archive contains only original configuration/authorization/prepared/system/wrapper/unit metadata needed by this operation; it is **not a mailbox backup**. File hashes and archive UID/GID/mode attributes were verified, then contents were extracted and hash-checked into a separate shadow directory. Original owner/mode/xattrs are recorded; the qualified coordinator also binds its own exact original metadata snapshots.

The administrative review bundle includes the full plan/profile snapshot, fingerprints, scoped preimage and preservation receipts. It was copied over SSH to testbox, matched to the VPS bundle hash, opened there, and its nested preimage was independently checked/extracted with matching hashes and original archive attributes. Private plan/bundle contents and key fingerprints are not published in Git.

No active `/etc/hostname`, hosts/cloud configuration, SMTP configuration, prepared authorization, original receipt, backup/monitor wrapper, DNS, firewall or service lifecycle was modified. No VPS/container restart, new SMTP account, Somanos DKIM key or inter-VPS network was introduced. New preparation artifacts/staged code/empty state storage are the only intentional server additions.

## R6 matrix — baseline versus unexecuted production reception

| ID | Current evidence | Production closure still required |
|---|---|---|
| T01 HTTP | Baseline 200 | Repeat after authorized migration |
| T02 SMTP | Baseline EHLO/STARTTLS valid | Repeat after migration |
| T03 IMAPS | Baseline validated TLS/NOOP | Repeat after migration |
| T04 Postfix | Container/image/start preserved during staging | Preserve through actual migration |
| T05 Dovecot | Same | Same |
| T06 OpenDKIM | Same | Same; no key/domain change |
| T07 SMTP identities | Config/registry/key-source baseline unchanged | Verify again after migration |
| T08 Queues | Zero; root/storage baseline retained | Preserve actual queue responsibility |
| T09 Backup nominal | Existing failure retained | New successful native production backup |
| T10 Monitor nominal | Existing stale-backup/export failure retained | Nominal result after actual fresh backup/export |
| T11 Backup timer | Configuration/calendar unchanged | Successful **real scheduled** invocation |
| T12 Monitor timer | Configuration/calendar unchanged | Successful **real scheduled** invocation |
| T13 Dependency cycles | Qualified design; existing dependencies captured | Verify no new production edge/cycle |
| T14 Locks | Isolated qualification accepted | Preserve lock contract; no destructive injection on production |
| T15 Concurrency | Isolated qualification accepted | Observe bounded ordinary production operation |
| T16 New encrypted backup | Not produced | Produce actual new ciphertext after authorization |
| T17 Integrity | Scoped preimage verified, not new mail ciphertext | Verify new ciphertext and all inner manifests |
| T18 Selective restore | Isolated candidate restore accepted; scoped metadata shadow checked | Actually restore new production backup in isolation |
| T19 Historical backups | Ten encrypted exports inventoried/preserved | Retain and compare after intervention |
| T20 Off-host copy | **Scoped review/preimage** copy verified | Existing mail-backup copy mechanism must copy new ciphertext |
| T21 Consumer independence | No consumer/lifecycle call during R5A | Retain independence through R5B/R6 |
| T22 OX-LC-01 | Task-based isolated mapping accepted | No global platform conformity claim; preserve applicable invariants |
| T23 Neighbours | All 12 existing containers preserved; unrelated pre-existing v2 pull failure noted | Repeat availability/state checks after migration |
| T24 Monitoring/alerts | Failures/journals retained; no disabling/reset | Verify nominal monitoring and retained alert functionality |
| T25 Rollback | Exact scoped preimage verified locally/off-host; isolated rollback accepted | Maintain authorized recoverability, do not restore mail data to repair identity |

The production hostname persistence **has not been observed through a reboot**. Prospective cloud policy passes; any production reboot requires a distinct approved maintenance window. The actual R6 timer/copy/restore evidence cannot be replaced by an isolated test or a manual service success.

## Evidence and administrative next action

Authoritative protected production run:

```text
/root/artifacts/infra-layer/MAIL-07C-R/production-preparation-20261228-01/
```

External observer/off-host review run:

```text
testbox:/home/somanos/artifacts/infra-layer/MAIL-07C-R/production-observer-20261228-01/
```

Both use the unchanged canonical artifact tool SHA-256 `9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`, remain pinned/resumable with recovery protections, and preserve failed preparation attempts. Required evidence includes `preflight.json`, `reception.json`, `scoped-preimage.json`, `preparation-unchanged.json`, the private plan/bundle and external baseline/off-host verification receipts. Cleanup remains preview-first; no required historical/qualification data was deleted.

Next: independent review and descriptor issuance using [the exact administrative reception request](MAIL-07C-R5A-Administrative-Reception.md). Supply the actual protected descriptor path and its SHA-256; a chat acknowledgement must not cause self-issuance. Recheck live plan freshness before any apply. Only then may R5B and the exact wrapper patch be applied, followed by separate R6 evidence. PR #50 remains draft; no merge/npm publication/Ox-OS migration is authorized or performed.
