# MAIL-08G1 — Production preparation

Status: **PREPARATION COMPLETE WITH BLOCKERS — NO MAINTENANCE AUTHORIZED OR EXECUTED**.
Read-only production observations: 2026-12-31, approximately 08:25–08:36 UTC.
The accepted MAIL-08 laboratory verdict remains unchanged. This report does not
extend that verdict to production, nor request permission to bypass its guards.

## Accepted release and independent staging

| Component | Exact reference |
|---|---|
| SDK source | `f77b1791c97727a3c8dcaa805107df60d3d98b65` |
| SDK version | `0.1.0-alpha.8-mail08.2` |
| Producer source | `71b5b15a016f65f72376a0f5f1f70c7f0abefe93` |
| Qualification source | `68aff9b0e893091ec9a5c36d5247f66e0035b154` |
| Capsule | `mail08-candidate-68aff9b0e893.tar.gz` |
| Capsule SHA-256 | `23b81dca80a68ca9bd153ed741d8b44b67d171094f8e63fb8304795da8af273a` |
| SDK SHA-256 | `220057a2a7df22af217670ac95ae6c5038b0175ee3ba430dc573dce29940f8e1` |

All 40 manifest members and all 58 SDK members match; SDK SHA-512 matches the
producer lock. Independent staging exists **on testbox only**, at
`/home/somanos/artifacts/infra-layer/MAIL-08G/preparation-20261231-01/work/independent-release/`.
No acquisition or installation was run on production. Its old producer directory
and installed SDK remain untouched. Proposed future immutable program location:
`/opt/infra-mail-pilot/releases/mail08-71b5b15a016f/`; it has not been created.

## Current production baseline

Oxymot is Debian 13.8, kernel `6.12.118+deb13-cloud-amd64`, 4 CPUs, 7,944,060 KiB
RAM, 5,774,088 KiB available, no swap, 54,636,871,680 disk bytes available and
4,544,244 free inodes. Node 22.23.3, Docker 29.9.2, Compose 5.6.1.

Static and transient hostname are `oxymot-fr`. Current authorization, machine
binding, storage device/inode and prepared approval digest agree. Approval SHA-256:
`301fb4a21141d98964f9b7b9c1e8c0f430d0369c01c6c4423727e237d9cb42a2`.
This verifies the current binding; no reboot or new identity migration was tested.
The existing identity guard was not changed or bypassed.

The old SDK is `0.1.0-alpha.7-mail07c.5`, source
`f2d6f5dc2536f8a9c5079a64f4322d948443adf3`, all 58 members exact. Its receipt and
member/program hashes are in [baseline.json](evidence/baseline.json).
The active producer `/opt/infra-mail-pilot/debian` is a real directory, not a
release symlink. It occupies 7,431,287 bytes. Service data occupies 48,848,042 bytes.

SQLite integrity passes: schema 0, desired/applied revision 28/28, equal states,
no pending operation, native generation 28. There are 11 live mailboxes, 6 aliases
and the existing enabled `oxymot-contact` account. Postfix queue count is zero.
No mailbox addresses, passwords or message content are published in these proofs.

Six MAIL roles run: Postfix, Dovecot, OpenDKIM, policy, Rspamd and filter-cache.
Their images, IDs, start times and ports, plus neighboring containers, are recorded
in the baseline. They have not been recreated. One unrelated pre-existing failure,
`oxymot-v2-pull.service`, remains outside this lot.

Trusted TLS 1.3 SMTP STARTTLS/NOOP and IMAPS NOOP succeed. Certificate SHA-256:
`89c5fc44a59f2ef9344a6c2620d1700e2be86bd12a0fddc403b6643477a905ad`.
No AUTH, DATA or external message was sent. Both institutional sites and both
`/blog/` URLs return HTTP 200. This is not authenticated mailbox reception testing.

WireGuard is unchanged: exact peer /32 routes, current handshakes and successful
health timer invocations on both hosts. No application flow has been opened.

## Actual schedules and restoration evidence

On 31 December the backup timer triggered at 01:15:16 UTC; its service exited zero
at 01:15:49. The actual off-server pull timer triggered at 08:02:09 UTC and its
service completed at 08:03:03. These are recorded executions, not merely enabled
timers or manually triggered qualification runs. MAIL and VPN health services
also have successful actual scheduled invocations in the evidence.

The copied encrypted object is
`20261231T011516Z-ae3d1844c25449daaf31ee532f766037.gpg`, 27,548,671 bytes,
SHA-256 `16b29dc0d301e6f0b199b6ddec942901b0438c29b709a6777c5e7099f4ae8168`.
Custodian decryption, bundle hashes and all 11 snapshots were verified: 395 files,
including 219 message files. A real Dovecot dsync restoration of a selected
45-message mailbox ran on testbox with network disabled; folders, message bytes,
flags and internal dates matched. No message content is included in Git.
An initial numeric-ownership read failure and the successful privileged verification
retry are both retained in the private evidence; the failure was not erased.

This proves the current selective mailbox recovery path. It **does not prove a
complete service/authority recovery**, and it is not a schema-2 backup reception.
See [the restore receipt](evidence/backup-integrity-and-selective-restore.json).

## Blocking production differences

1. **Native checkpoint mount contract is not satisfied.** The service root is an
   ordinary directory on `/dev/sda1`, mounted at `/`. The accepted checkpoint reader
   requires a dedicated ext4 mount/UUID at the logical service root and an archive
   on another device. Static comparison of `profiles/mail/admin/checkpoint.py`
   with `findmnt` proves `MAIL_RESTORE_DEDICATED_MOUNT_REQUIRED` would refuse this
   layout. No production checkpoint command was run to trigger a fence or failure.
   Never weaken that guard or invoke its worker behind it.
2. **The scheduled selective export is not a full administrative rollback.** It
   includes a consistent SQLite copy, prepared configuration and registry data;
   it does not include the active admin secret file, owner/bootstrap markers,
   request journal, policy counters, Postfix spool or service owner marker.
   Consequently it cannot alone satisfy the runbook's full service recovery gate.
3. **Supervision races planned maintenance.** The current monitor treats stopped
   MAIL roles as critical and can stop the MAIL unit and firewall. Cold upgrade
   and sender-domain catalog operations may recreate all six roles. A bounded,
   logged stop/wait/resume of the monitor timer must be explicitly approved and
   qualified, or a separately received maintenance-aware mechanism used. No timer
   has been stopped, disabled or rescheduled during G1.
4. **Target operational integration needs exact qualification.** The runbook's
   four-container laboratory wording is insufficient for this six-role installation.
   Recovery and downgrade behavior, filtering roles, entry-point changes and
   maintenance coordination must be tested together on a representative isolated
   target before an executable production window is approved. No old-reader
   direct downgrade through a recovery marker is promised.

These differences do not invalidate the accepted isolated candidate. They prevent
safe installation under the current production recovery contract. A new storage
layout would change host/storage authorization and requires separately qualified
migration and administrative approval; it is not an implicit MAIL upgrade.

## Proposed gated maintenance plan

The exact non-executable plan is [maintenance-plan.json](maintenance-plan.json).
It is a proposal, not an administrative grant or a signed authorization.

1. Resolve the recovery gap in isolation with the unchanged accepted candidate.
   Receive any additional operational adapter or storage migration separately.
   Demonstrate full recovery, old-reader compatibility and preservation of later
   accepted messages and queued messages; qualify the six-role sequence.
2. Freeze reviewed operational diffs and refresh all fingerprints/revisions before
   seeking approval of an executable plan. Any divergence stops execution.
3. In an approved window, preserve original SDK/source, authorization, configuration,
   unit files, TLS hooks, secrets and complete state using the qualified recovery
   path. Verify encryption, off-server integrity and actual isolated restoration.
4. Acquire the exact SDK formally into the independent new release as service owner.
   Do not overlay the 58 old installed members or regenerate their reference lock.
5. Coordinate the monitor without altering its schedule or hiding prior failures.
   Close MAIL admissions and apply only native runtime/schema/domain operations
   with current revision preconditions and unique durable request IDs. Persist
   request outputs and interruption/reconciliation evidence.
6. Prepare sender-only `somanos.com`, selector `apps2027a`, protected local RSA-2048
   key through the native secret mechanism. Create `ghost-somanos` **disabled**,
   exact envelope/header From `contact@somanos.com`, 10/minute, 100/day, 5 recipients.
   No receiving domain or mailbox is created. No Ghost transport is activated.
7. Repoint approved entry points and resume supervision; verify native guards,
   all existing accounts, six roles, queues, neighbors and WireGuard. Observe
   actual backup, off-server copy and health timer executions after the change.

Entry points requiring reviewed path changes: MAIL service ExecStart/ExecStop,
the backup wrapper's operator and admin-module imports, TLS deployment hook and
manual operator entry points. The active unit and helper fingerprints are recorded
in the baseline. There is no installed `create-mailbox` helper to repoint today;
if one is introduced, it must explicitly target the received operator. The old
directory remains available for rollback. Systemd daemon-reload does not imply
restarting SMTP; runtime/domain changes may recreate six MAIL roles. Unrelated
services, the public TLS identity and existing private-client configuration stay
outside the change scope.

Budget provisionally 10–15 minutes of MAIL interruption, reserve a 30-minute
window. This estimate is **not qualified** until the recovery and six-role tests
complete. Existing backup took 33 seconds; it does not measure a full checkpoint
or restoration window. Post-change observation of the daily 01:15 UTC timer and
hourly copy extends reception beyond the maintenance window.

Required approvals: receipt of any additional operational recovery component;
exact executable plan and bounded monitor coordination; any native administrative
authorization descriptors demanded by unchanged guards. No grant is auto-issued.
No production approval is requested for an incomplete rollback path.

## Retention and handoff

Authoritative private artifacts (including protected restored mail) remain pinned:
`testbox:/home/somanos/artifacts/infra-layer/MAIL-08G/preparation-20261231-01/`.
Original ciphertext remains in the existing mail-production custodian repository.
Use the canonical `tooling/artifacts.py` and `tooling/artifacts-cleanup` only;
preview is default, and this resumable/pinned/required run is not eligible for
deletion. Never move or publish decrypted mail or custodian keys into Git.

Next step is review of these findings and resolution of the isolated recovery
gate. G2/G3 remain pending explicit approval of the final maintenance plan.
