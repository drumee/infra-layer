# Host identity migration — production reception and execution gate

**No production installation is authorized by the isolated qualification.** Obtain a new explicit approval for the exact archive and scoped operation below. A production reboot is a separate decision because it affects neighbouring services.

## Exact candidate

- Code commit: `a387b41e478a0f193d8ca8393c55c93f47719a5d`.
- Four-file capsule SHA-256: `e64257fc37fd7765a6207171a78d73ee8ca66c8af6d5f7ccfb16ca6cfff7a083`.
- Archive SHA-256: `71d98b6f4e2e40270bf006668317e9f9377eeb14cd1d17b79c70d9daebefadc9`.
- Private testbox archive: `/home/somanos/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01/evidence/host-identity-a387b41e478a-a.tar.gz`.
- Frozen SDK/distribution references: `f2d6f5dc2536f8a9c5079a64f4322d948443adf3` / `b59220b9bac5e2f0ea6e465c05b64c7446087f59`.

This is a local allowlisted one-shot release, not an npm publication or a global SDK/distribution update. The archive was built twice with identical bytes and matched the four files exercised in the VM. Qualification helpers are versioned separately in the same branch; do not install them on production.

## Before approval/execution

1. Refresh the read-only inventory. Confirm the installed 58-member SDK inventory and producer files still match the qualified baseline. Record the current native refusal, timers, provider container IDs/StartedAt/images, queue and storage identities, public SMTP identities, TLS and neighbouring service availability. Preserve existing failures and logs.
2. Verify continuity using the original receipt's machine/Docker/root binding, filesystem UUID and available cloud/DMI corroboration. Do not treat identifiers or hashes as cryptographic attestation. Investigate any divergence; do not reseal or recalculate authorization to conceal it.
3. Confirm the intended transition remains `vps-c5f4cd75` → `oxymot-fr`, with the effective hostname already `oxymot-fr`. Check `getent hosts oxymot-fr` using the existing NSS configuration. The candidate preserves `/etc/hosts` and public DNS/PTR/EHLO. If local resolution is unavailable, stop for a separately reviewed remedy.
4. Review the actual effective cloud-init configuration, including higher-priority user-data. The lab covered an old cached provider hostname and user-data-managed `/etc/hosts`; only `preserve_hostname: true` is added. An explicit higher-priority `preserve_hostname: false` is a blocker requiring review, not permission to disable cloud-init or edit provider caches. The production reboot behaviour must be observed in an approved window; a lab reboot is not a production reboot proof.
5. Create a new canonical private production artifact run with the unchanged `tooling/artifacts.py` (SHA-256 `9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`). Pin it and retain qualification/backup protections. Capture the scoped configuration/metadata/wrapper preimage and verify its integrity off the execution path. No application or whole-SMTP backup is triggered by identity migration: recovery data concerns this operation's own metadata and system settings.
6. Stage the reviewed archive into a new root-owned release directory, never over the installed `.cache/consumer`. Verify archive, manifest, every member, ownership and permissions before execution. Runtime must contain exactly four files, no bytecode or extra modules. Use `python3 -I -B`.
7. Prepare a root-owned read-only profile with the **actual** production paths, deployment UID/GID and a root-owned mode-0700 persistent state directory. Verify its storage/retention policy; never place the approval ledger in an ephemeral/automatically cleaned location. The existing managed identity drop-in path must be absent or owned by this contract, otherwise stop.
8. Generate a read-only private plan. Independent administrative review must bind the exact code, plan, stable fingerprints, original receipt/config/prepared hashes, system-policy fingerprints, initial hostname and old/new identities. Create the separate root-owned mode-0400 single-link bounded grant described in [the operating contract](host-identity-operations.md). Do not manufacture a grant from a boolean, self-issue one in the coordinator, modify a signed/protected registry manually, or reuse a lab grant.

## Execution after a new explicit authorization

Use the reviewed paths/hashes, not example placeholders verbatim:

```sh
python3 -I -B RELEASE/runtime/cli.py plan \
  --profile PROFILE --target oxymot-fr --request-id REQUEST_UUID --out PLAN

# Independent plan reception and grant creation happen here.
python3 -I -B RELEASE/runtime/cli.py apply \
  --plan PLAN --approval-file GRANT --approval-sha256 GRANT_FILE_SHA256

python3 -I -B RELEASE/runtime/cli.py status --plan PLAN
```

Prefer a quiet maintenance interval between existing scheduled jobs without disabling timers/supervision. Contention returns a bounded refusal; no recursive lifecycle operation is introduced. If a scheduled job encounters the barrier, retain its native refusal and verify its later real scheduled recovery. Never clear a failed state as a substitute for a successful job.

The operation must not invoke application lifecycle, SMTP backup/restore, Compose activation, service restart/recreation, firewall/DNS/TLS modification, Ghost, WireGuard or a global package update. It writes only the approved successor authorization/configuration facets, static/effective hostname, managed persistence drop-in and protected transaction state; `/etc/hosts` stays unchanged.

## Backup error patch

Confirm the installed wrapper's current SHA-256 is still:

```text
0a89947ae8e51857911f45ac6507f79db37a5d236d59d0cabc2020e3cd7a9073
```

Use the packaged patch producer to write a private candidate output, without running it:

```sh
python3 -I -B RELEASE/backup-patch/mail07cr-patch-backup.py ORIGINAL CANDIDATE
```

Expected output SHA-256:

```text
0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec
```

The standalone archive retains the repository-relative `docs/.../backup-native-error.diff` path alongside `backup-patch/` so the strict producer can find its reviewed diff. After checking output and original preimage, install the exact output atomically while preserving original owner/group/mode/ACL/xattrs. Do not install the adapted laboratory wrapper: its paths, synthetic encryption recipient, firewall fixture and accelerated timers are explicitly test-only.

## Production reception still required

- The unchanged native guard/preflight accepts the new protected v1 successor; original receipt remains intact.
- Static/effective names are `oxymot-fr`; NSS works; the persistence policy is the approved one.
- Original source/cache, transport generation, public SMTP identities, DNS/MX/PTR/EHLO, certificates, keys, accounts, provider container IDs/StartedAt/images, queue/storage and neighbours are preserved during migration.
- A real native backup produces new encrypted output; verify ciphertext/inner manifests, existing off-host copy and actual selective restoration in isolation, using authorized custodians and confidential evidence.
- Observe successful **actual scheduled** backup, monitor and off-host-copy timer invocations. A manual success alone cannot close production R6.
- Monitor and alerts remain enabled and functional; no failed evidence is discarded. Record all 25 production reception controls separately from the isolated candidate results.

## Interrupted operation and rollback

Use the same non-expired reviewed grant and `reconcile` for the same operation. Unknown mixed files, altered code/source/system policy, foreign barriers or changed bindings must remain refused. Never delete a barrier or consumption ledger manually. An expired operation needs fresh journal-bound rollback authority; interrupted rollback renewal also requires a fresh exact-journal grant.

Preferred compatible-code rollback retains the valid new v1 successor and `oxymot-fr` persistence, while retiring the one-shot launcher and/or restoring the exact original wrapper. Legacy maintenance works independently of the capsule; this was tested with native backup, TLS maintenance and restoration.

A full authorization/system rollback requires a fresh explicit grant bound to the exact current journal. It restores the original scoped bytes/attributes and the initial effective hostname, without restoring mail data or restarting services. Because production started with an already-renamed effective name and old authorization/static settings, that recovery intentionally restores a host-guard refusal and may restore the old boot policy. It is not nominal operation and must not silently undo the owner's chosen persistent hostname. Stop for review rather than forcing unknown post-migration changes back to an old snapshot.

Keep the original/successor receipts, grants, journal, exact old capsule and all valid backups. Retention uses only the canonical preview-first `artifacts-cleanup`; no evidence is eligible while pinned, needed for qualification/backup/recovery or attached to a live/resumable execution.
